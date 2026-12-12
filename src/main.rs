#![forbid(unsafe_code)]

use clap::{ArgAction, Parser, Subcommand, ValueEnum, error::ErrorKind};
use problemarium::{
    BuildRequest, Cancellation, ConfigOverrides, ConfigRequest, ErrorCode, ProblemariumError, Stage,
};
use serde::Serialize;
use serde_json::{Value, json};
use std::ffi::OsString;
use std::io::{self, Write};
use std::path::PathBuf;
use std::process::ExitCode;

#[derive(Debug, Parser)]
#[command(
    name = "problemarium",
    version,
    about = "Build evidence-backed Problemarium books"
)]
struct Cli {
    #[arg(long, global = true, value_enum, action = ArgAction::Set, help = "Output format: text or json")]
    format: Option<OutputFormat>,
    #[command(subcommand)]
    command: Command,
}

#[derive(Debug, Subcommand)]
enum Command {
    /// Discover, snapshot, and build a collection book.
    Build {
        #[arg(long, default_value = "main")]
        collection: String,
        #[arg(long, default_value = ".")]
        source_root: PathBuf,
        #[arg(long)]
        output: PathBuf,
        #[arg(long)]
        config: Option<PathBuf>,
        #[arg(long)]
        pdflatex: Option<String>,
        #[arg(long)]
        generate_only: bool,
    },
}

#[derive(Debug, Clone, Copy, Default, ValueEnum, Serialize)]
#[serde(rename_all = "lowercase")]
enum OutputFormat {
    #[default]
    Text,
    Json,
}

#[derive(Serialize)]
struct Failure<'a> {
    code: ErrorCode,
    stage: Stage,
    message: &'a str,
    path: Option<String>,
    path_bytes_hex: Option<String>,
    cause: Option<String>,
}

fn main() -> ExitCode {
    let args: Vec<OsString> = std::env::args_os().collect();
    let bootstrap_json = raw_json_format(&args);
    let cli = match Cli::try_parse_from(args) {
        Ok(cli) => cli,
        Err(error)
            if matches!(
                error.kind(),
                ErrorKind::DisplayHelp | ErrorKind::DisplayVersion
            ) =>
        {
            let _ = error.print();
            return ExitCode::SUCCESS;
        }
        Err(error) => {
            if bootstrap_json {
                let document = error_envelope(
                    None,
                    &ProblemariumError::new(
                        ErrorCode::Argument,
                        Stage::Arguments,
                        error.to_string(),
                        None,
                    ),
                );
                let _ = write_document(true, &document);
            } else {
                let _ = writeln!(io::stderr().lock(), "{error}");
            }
            return ExitCode::from(2);
        }
    };
    let json_output = matches!(cli.format.unwrap_or_default(), OutputFormat::Json);
    let collection = match &cli.command {
        Command::Build { collection, .. } => collection.clone(),
    };
    let status = match run(cli.command) {
        Ok(document) => {
            if let Err(error) = write_document(json_output, &document)
                && error.kind() != io::ErrorKind::BrokenPipe
            {
                let published = document["output"].as_str().unwrap_or("<unknown output>");
                let _ = writeln!(
                    io::stderr().lock(),
                    "problemarium: cannot write result to stdout: {error}; published output remains at {published}"
                );
                return ExitCode::from(1);
            }
            0
        }
        Err(error) => {
            let code = if error.code == ErrorCode::Cancelled {
                match error.signal {
                    Some(2) => 130,
                    Some(15) => 143,
                    _ => 1,
                }
            } else if error.code == ErrorCode::Argument {
                2
            } else {
                1
            };
            if let Err(write_error) = report_error(json_output, &collection, &error)
                && write_error.kind() != io::ErrorKind::BrokenPipe
            {
                let _ = writeln!(
                    io::stderr().lock(),
                    "problemarium: cannot write failure result to stdout: {write_error}"
                );
                return ExitCode::from(1);
            }
            code
        }
    };
    ExitCode::from(status as u8)
}

fn run(command: Command) -> Result<Value, ProblemariumError> {
    let Command::Build {
        collection,
        source_root,
        output,
        config,
        pdflatex,
        generate_only,
    } = command;
    let working_directory = std::env::current_dir().map_err(|error| {
        ProblemariumError::new(
            ErrorCode::Io,
            Stage::Arguments,
            "cannot determine working directory",
            None,
        )
        .caused_by(error)
    })?;
    let mut config_request = ConfigRequest::new(source_root, working_directory);
    config_request.explicit_config = config;
    config_request.collection = collection.clone();
    config_request.overrides = ConfigOverrides { pdflatex };
    let config = problemarium::load_config(&config_request)?;
    let level = match config.logging_level() {
        "trace" => twyg::LogLevel::Trace,
        "debug" => twyg::LogLevel::Debug,
        "info" => twyg::LogLevel::Info,
        "warn" => twyg::LogLevel::Warn,
        "error" => twyg::LogLevel::Error,
        "off" => twyg::LogLevel::Fatal,
        _ => unreachable!("configuration validates logging level"),
    };
    let options = twyg::OptsBuilder::new()
        .output(twyg::Output::Stderr)
        .coloured(config.logging_coloured())
        .level(level)
        .build()
        .map_err(|error| {
            ProblemariumError::new(
                ErrorCode::Logging,
                Stage::Configuration,
                "cannot build logger options",
                None,
            )
            .caused_by(error)
        })?;
    twyg::setup(options).map_err(|error| {
        ProblemariumError::new(
            ErrorCode::Logging,
            Stage::Configuration,
            "cannot initialize logger",
            None,
        )
        .caused_by(error)
    })?;
    if config.logging_level() == "off" {
        log::set_max_level(log::LevelFilter::Off);
    }
    let cancel = Cancellation::new();
    signal_hook::flag::register(signal_hook::consts::SIGINT, cancel.interrupt_flag()).map_err(
        |error| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Arguments,
                "cannot register SIGINT handler",
                None,
            )
            .caused_by(error)
        },
    )?;
    signal_hook::flag::register(signal_hook::consts::SIGTERM, cancel.terminate_flag()).map_err(
        |error| {
            ProblemariumError::new(
                ErrorCode::Io,
                Stage::Arguments,
                "cannot register SIGTERM handler",
                None,
            )
            .caused_by(error)
        },
    )?;
    let result = problemarium::build(
        &BuildRequest {
            config,
            output,
            generate_only,
        },
        &cancel,
    )?;
    Ok(success_envelope(&collection, result))
}

fn raw_json_format(args: &[OsString]) -> bool {
    let mut selected = None;
    let mut iter = args.iter().skip(1);
    while let Some(argument) = iter.next() {
        let Some(argument) = argument.to_str() else {
            continue;
        };
        if argument == "--" {
            break;
        }
        if argument == "--format" {
            if let Some(value) = iter
                .next()
                .and_then(|value| value.to_str())
                .filter(|value| *value == "json" || *value == "text")
            {
                selected = Some(value == "json");
            }
        } else if let Some(value) = argument.strip_prefix("--format=")
            && (value == "json" || value == "text")
        {
            selected = Some(value == "json");
        }
    }
    selected.unwrap_or(false)
}

fn success_envelope(collection: &str, result: problemarium::BuildResult) -> Value {
    json!({
        "schema_version": 1,
        "operation": "build",
        "outcome": "success",
        "collection": collection,
        "rendered": result.rendered,
        "output": result.output,
        "artifacts": result.artifacts,
        "counts": {"topics": result.topics, "problems": result.problems, "attachments": result.attachments},
        "diagnostic": null,
        "retained_stage": null
    })
}

fn report_error(json_output: bool, collection: &str, error: &ProblemariumError) -> io::Result<()> {
    if json_output {
        let document = error_envelope(Some(collection), error);
        write_document(true, &document)
    } else {
        let _ = writeln!(
            io::stderr().lock(),
            "problemarium: {} [{} / {:?}]",
            error.message,
            serde_json::to_string(&error.code)
                .unwrap_or_default()
                .trim_matches('"'),
            error.stage
        );
        if let Some(path) = &error.path {
            let _ = writeln!(io::stderr().lock(), "  path: {}", path.display());
        }
        if let Some(cause) = error.cause_text() {
            let _ = writeln!(io::stderr().lock(), "  cause: {cause}");
        }
        if let Some(stage) = &error.retained_stage {
            let _ = writeln!(
                io::stderr().lock(),
                "  retained staging directory: {}",
                stage.display()
            );
        }
        Ok(())
    }
}

fn error_envelope(collection: Option<&str>, error: &ProblemariumError) -> Value {
    let path = error.path.as_deref();
    let path_text = path.and_then(|path| path.to_str()).map(str::to_owned);
    let path_bytes_hex = path
        .filter(|_| path_text.is_none())
        .map(|path| path_bytes_hex(path));
    let diagnostic = Failure {
        code: error.code,
        stage: error.stage,
        message: &error.message,
        path: path_text,
        path_bytes_hex,
        cause: error.cause_text(),
    };
    let retained_stage = error
        .retained_stage
        .as_deref()
        .and_then(|path| path.to_str())
        .map(str::to_owned);
    json!({
        "schema_version": 1,
        "operation": "build",
        "outcome": "error",
        "collection": collection,
        "rendered": null,
        "output": null,
        "artifacts": [],
        "counts": error.counts,
        "diagnostic": diagnostic,
        "retained_stage": retained_stage
    })
}

fn write_document(json_output: bool, document: &Value) -> io::Result<()> {
    let bytes = if json_output {
        serde_json::to_vec(document).map_err(io::Error::other)?
    } else if document["outcome"] == "success" {
        format!(
            "Built {} problems across {} topics in {}\n",
            document["counts"]["problems"],
            document["counts"]["topics"],
            document["output"].as_str().unwrap_or("<output>")
        )
        .into_bytes()
    } else {
        format!(
            "{}\n",
            document["diagnostic"]["message"]
                .as_str()
                .unwrap_or("Problemarium command failed")
        )
        .into_bytes()
    };
    let mut stdout = io::stdout().lock();
    stdout.write_all(&bytes)?;
    if json_output {
        stdout.write_all(b"\n")
    } else {
        Ok(())
    }
}

fn path_bytes_hex(path: &std::path::Path) -> String {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        path.as_os_str()
            .as_bytes()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect()
    }
    #[cfg(not(unix))]
    path.to_string_lossy()
        .as_bytes()
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect()
}
