use clap::{Parser, Subcommand};
use colored::*;
use tokio::{
    io::{AsyncBufReadExt, AsyncWriteExt, BufReader},
    net::{TcpListener, TcpStream},
    sync::broadcast,
};

#[derive(Parser)]
#[command(name = "RustChat")]
#[command(about = "Простой TCP чат", long_about = None)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    #[command(about = "Запустить режим сервера")]
    Server {
        #[arg(short, long, default_value_t = 8080, help = "Порт для прослушивания")]
        port: u16,
    },
    #[command(about = "Запустить режим клиента")]
    Client {
        #[arg(short, long, default_value = "127.0.0.1:8080", help = "Адрес сервера")]
        address: String,

        #[arg(short, long, help = "Имя пользователя")]
        username: String,
    },
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let cli = Cli::parse();

    match &cli.command {
        Commands::Server { port } => {
            run_server(*port).await?;
        }
        Commands::Client { address, username } => {
            run_client(address, username).await?;
        }
    }

    Ok(())
}

async fn run_server(port: u16) -> Result<(), Box<dyn std::error::Error>> {
    let addr = format!("0.0.0.0:{}", port);
    let listener = TcpListener::bind(&addr).await?;
    println!("{} {}", "Сервер запущен на".green(), addr);

    let (tx, _rx) = broadcast::channel(100);

    loop {
        let (mut socket, addr) = listener.accept().await?;
        println!("Новое подключение: {}", addr);

        let tx = tx.clone();
        let mut rx = tx.subscribe();

        tokio::spawn(async move {
            let (reader, mut writer) = socket.split();
            let mut reader = BufReader::new(reader);
            let mut line = String::new();

            loop {
                tokio::select! {
                    result = reader.read_line(&mut line) => {
                        if result.unwrap_or(0) == 0 {
                            break;
                        }
                        let _ = tx.send(line.clone());
                        line.clear();
                    }
                    result = rx.recv() => {
                        if let Ok(msg) = result {
                            if writer.write_all(msg.as_bytes()).await.is_err() {
                                break;
                            }
                        }
                    }
                }
            }
            println!("Клиент отключился: {}", addr);
        });
    }
}

async fn run_client(address: &str, username: &str) -> Result<(), Box<dyn std::error::Error>> {
    let stream = TcpStream::connect(address).await?;
    println!("{} {}", "Подключено к серверу:".green(), address);
    println!("Ваше имя: {}", username.bold().cyan());

    let (reader, mut writer) = stream.split();
    
    let (mut quit_tx, mut quit_rx) = tokio::sync::mpsc::channel::<()>(1);
    let username_owned = username.to_string();

    tokio::spawn(async move {
        let mut reader = BufReader::new(reader);
        let mut line = String::new();
        loop {
            tokio::select! {
                result = reader.read_line(&mut line) => {
                    match result {
                        Ok(0) => { 
                            println!("{}", "Сервер разорвал соединение.".red()); 
                            let _ = quit_tx.send(()).await; 
                            break; 
                        } 
                        Ok(_) => {
                            let msg = line.trim();
                            let user_tag = format!("@{}", username_owned);
                            if msg.contains(&user_tag) {
                                println!("{}", msg.on_yellow().black());
                            } else {
                                println!("{}", msg);
                            }
                            line.clear();
                        }
                        Err(_) => { break; }
                    }
                }
                _ = quit_tx.closed() => break,
            }
        }
    });

    let mut stdin = BufReader::new(tokio::io::stdin());
    let mut input_line = String::new();

    loop {
        tokio::select! {
            res = stdin.read_line(&mut input_line) => {
                if res.unwrap_or(0) == 0 { break; }
                let msg = format!("{}: {}", username, input_line);
                if writer.write_all(msg.as_bytes()).await.is_err() {
                    break;
                }
                input_line.clear();
            }
            _ = quit_rx.recv() => {
                break;
            }
        }
    }

    Ok(())
}
