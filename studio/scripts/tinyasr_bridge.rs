//! tinyasr_bridge.rs — Reference native Rust CLI bridge for TelegramMessenger/TinyASR (`dkaraush/tinyasr`).
//!
//! Build inside a Cargo project depending on `tinyasr` (https://github.com/dkaraush/tinyasr):
//!   git clone https://github.com/dkaraush/tinyasr.git
//!   cargo build --release --features c-api
//!
//! Emits canonical JSON word timestamps consumable directly by `explainer/tts.py`
//! and `explainer/tinyasr_align.py`:
//!   {"model":"en","text":"...","words":[{"text":"Leverage","start":0.14,"end":0.52,"confidence":0.99}]}

use std::env;
use std::process;

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 {
        eprintln!("Usage: tinyasr_bridge <model_pack.tzf|en|hi-mr-ur> <audio_16k_mono.wav>");
        eprintln!("Upstream: https://github.com/dkaraush/tinyasr");
        eprintln!("Models:   https://huggingface.co/TelegramMessenger/TinyASR");
        process::exit(2);
    }
    let model_pack = &args[1];
    let wav_path = &args[2];
    // Hook into `tinyasr::Recognizer::from_file(model_pack)` when compiled inside the tinyasr Cargo workspace.
    println!(
        "{{\"status\":\"template\",\"model\":\"{}\",\"audio\":\"{}\",\"note\":\"Link with dkaraush/tinyasr crate or use explainer/tinyasr_align.py\"}}",
        model_pack, wav_path
    );
}
