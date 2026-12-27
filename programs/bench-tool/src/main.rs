//! Petit programme du banc : charge un modèle de l'app une fois, puis lit une liste de sons.
//! L'alimentation du moteur copie celle de `--transcribe-file` (app/src/cli.rs), avec en plus
//! une langue imposée, les aperçus coupés, le décodage de dictée et le détail des segments.
use std::{collections::HashSet, fs, io::Write, path::Path, time::Instant};

use serde_json::{Value, json};
use souffle_lib::constants::{SAMPLE_RATE_F64, SILENCE_SUFFIX_SAMPLES};
use souffle_lib::engine::{
    ModelLocation, TranscriptionEngine, TranscriptionSegment, collapse_whitespace, create_engine,
    resolve_transcription_profile,
};

fn wav(path: &Path) -> Result<(Vec<f32>, u32), String> {
    let mut r = hound::WavReader::open(path).map_err(|e| e.to_string())?;
    let s = r.spec();
    if s.channels != 1 {
        return Err("son non mono".into());
    }
    let x: Result<Vec<f32>, _> = match (s.sample_format, s.bits_per_sample) {
        (hound::SampleFormat::Float, 32) => r.samples::<f32>().collect(),
        (hound::SampleFormat::Int, 16) => {
            r.samples::<i16>().map(|v| v.map(|v| v as f32 / i16::MAX as f32)).collect()
        }
        other => return Err(format!("format non géré {other:?}")),
    };
    Ok((x.map_err(|e| e.to_string())?, s.sample_rate))
}

fn resample(x: Vec<f32>, from: u32, to: u32) -> Vec<f32> {
    if from == to || x.is_empty() {
        return x;
    }
    let mut r = souffle_lib::audio::Resampler::new(from, 1, to, 1.0);
    let mut out = r.process(&x);
    out.extend(r.flush());
    out
}

fn peak_rss() -> i64 {
    let mut u: libc::rusage = unsafe { std::mem::zeroed() };
    unsafe { libc::getrusage(libc::RUSAGE_SELF, &mut u) };
    u.ru_maxrss
}

fn one(
    e: &mut dyn TranscriptionEngine,
    path: &str,
    lang: Option<&str>,
    details: bool,
    live: bool,
    previews: bool,
) -> Result<Value, String> {
    let req = e.audio_requirements();
    let rate = req.sample_rate_hz;
    let hop = req.chunk_size_samples.max(1) as usize;
    let (x, sr) = wav(Path::new(path))?;
    let mut x = resample(x, sr, rate);
    let audio = x.len();
    let suffix = (SILENCE_SUFFIX_SAMPLES as f64 / SAMPLE_RATE_F64 * rate as f64).round() as usize;
    x.resize(audio + suffix, 0.0);
    e.reset_state().map_err(|e| e.to_string())?;

    let (mut in_audio, mut after, mut slowest) = (0.0f64, 0.0f64, 0.0f64);
    let mut finals: Vec<String> = vec![];
    let mut events: Vec<Value> = vec![];
    let mut langs: Vec<String> = vec![];
    let mut pos = 0usize;
    let mut take = |e: &dyn TranscriptionEngine, segs: Vec<TranscriptionSegment>, pos: usize, ms: f64| {
        for s in segs {
            let t = e.normalize_text(&s.text);
            if details {
                events.push(json!([
                    (pos as f64 / rate as f64 * 1000.0).round() / 1000.0,
                    s.is_final, t, (s.start_time * 1000.0).round() / 1000.0,
                    (s.end_time * 1000.0).round() / 1000.0, (ms * 10.0).round() / 10.0
                ]));
            }
            if s.is_final {
                if let Some(l) = s.language { langs.push(l); }
                if !t.trim().is_empty() { finals.push(t); }
            }
        }
    };
    // Au rythme de la voix : un pas n'est donné qu'une fois « dit ». Le silence final suit d'un coup,
    // aperçus coupés, comme à l'arrêt d'une dictée dans l'app.
    e.set_preview_enabled(previews);
    let start = Instant::now();
    let mut stopped = false;
    for c in x.chunks(hop) {
        let mut f = c.to_vec();
        f.resize(hop, 0.0);
        if live {
            if pos < audio {
                let due = (pos + hop).min(audio) as f64 / rate as f64;
                let late = due - start.elapsed().as_secs_f64();
                if late > 0.0 { std::thread::sleep(std::time::Duration::from_secs_f64(late)); }
            } else if !stopped {
                e.set_preview_enabled(false);
                stopped = true;
            }
        }
        let t0 = Instant::now();
        let segs = e.transcribe(&f, lang).map_err(|e| format!("transcribe: {e}"))?;
        let ms = t0.elapsed().as_secs_f64() * 1000.0;
        if pos < audio { in_audio += ms } else { after += ms }
        slowest = slowest.max(ms);
        pos += hop;
        take(&*e, segs, if live { (start.elapsed().as_secs_f64() * rate as f64) as usize } else { pos }, ms);
    }
    let t0 = Instant::now();
    let segs = e.flush().map_err(|e| format!("flush: {e}"))?;
    let ms = t0.elapsed().as_secs_f64() * 1000.0;
    after += ms;
    let wall = start.elapsed().as_secs_f64();
    take(&*e, segs, if live { (wall * rate as f64) as usize } else { pos }, ms);
    let mut v = json!({
        "texte": collapse_whitespace(&finals.join(" ")),
        "audio_s": audio as f64 / rate as f64,
        "ms_pendant": in_audio, "ms_apres": after, "ms_total": in_audio + after,
        "ms_pas_max": slowest, "langues": langs,
    });
    if live { v["attente_ms"] = json!((wall - audio as f64 / rate as f64) * 1000.0); }
    if details { v["segments"] = json!(events); }
    Ok(v)
}

fn main() {
    if std::env::var("SOUFFLE_APP_IDENTIFIER").map_or(true, |v| !v.starts_with("com.souffle.desktop.banc")) {
        eprintln!("SOUFFLE_APP_IDENTIFIER doit désigner un profil du banc");
        std::process::exit(9);
    }
    let _ = tracing_subscriber::fmt()
        .with_env_filter(tracing_subscriber::EnvFilter::try_from_env("SOUFFLE_LOG")
            .unwrap_or_else(|_| tracing_subscriber::EnvFilter::new("souffle=warn,warn")))
        .with_writer(std::io::stderr).try_init();
    let cfg: Value = serde_json::from_str(&fs::read_to_string(std::env::args().nth(1).expect("tâche.json")).expect("tâche"))
        .expect("tâche json");
    let s = |k: &str| cfg[k].as_str().unwrap_or("").to_string();
    let base = cfg["base"].clone();
    let lang = cfg["langue"].as_str().filter(|l| *l != "auto").map(str::to_string);
    let out_path = s("sortie");
    let done: HashSet<(String, i64)> = fs::read_to_string(&out_path).unwrap_or_default().lines()
        .filter_map(|l| serde_json::from_str::<Value>(l).ok())
        .filter_map(|v| Some((v["id"].as_str()?.to_string(), v["passe"].as_i64()?))).collect();
    let jobs: Vec<Value> = cfg["sons"].as_array().expect("sons").iter()
        .filter(|j| !done.contains(&(j["id"].as_str().unwrap().to_string(), j["passe"].as_i64().unwrap()))).cloned().collect();
    if jobs.is_empty() { return; }
    let mut out = fs::OpenOptions::new().create(true).append(true).open(&out_path).expect("sortie");

    let t0 = Instant::now();
    let profile = resolve_transcription_profile(Some(&s("moteur")), Some(&s("modele")), Some(&s("support"))).expect("profil");
    assert!(souffle_lib::models::model_exists(&profile), "modèle absent");
    let mut e = create_engine(&profile).expect("moteur");
    let dir = match souffle_lib::models::model_location(&profile).expect("emplacement") {
        ModelLocation::Files(p) => { e.load_model(&p).expect("chargement"); p.display().to_string() }
        ModelLocation::SystemSpeech { locale } => { e.load_system_assets(&locale).expect("chargement"); format!("système {locale}") }
    };
    let load_ms = t0.elapsed().as_secs_f64() * 1000.0;
    let load_rss = peak_rss();
    eprintln!("charge {dir} en {load_ms:.0} ms");
    let previews = cfg["apercus"].as_bool().unwrap_or(true);
    let live = cfg["temps_reel"].as_bool().unwrap_or(false);
    e.set_dictation_decoding(cfg["dictee"].as_bool().unwrap_or(false));

    for (rank, j) in jobs.iter().enumerate() {
        let id = j["id"].as_str().unwrap();
        eprintln!("debut {id}");
        let mut v = match one(e.as_mut(), j["fichier"].as_str().unwrap(), lang.as_deref(), cfg["details"].as_bool().unwrap_or(false), live, previews) {
            Ok(v) => v,
            Err(err) => json!({"erreur": err}),
        };
        for (k, b) in base.as_object().into_iter().flatten() { v[k] = b.clone(); }
        v["id"] = json!(id);
        v["passe"] = j["passe"].clone();
        v["rang"] = json!(rank);
        v["ms_chargement"] = json!(load_ms);
        v["memoire_chargement"] = json!(load_rss);
        v["memoire_max"] = json!(peak_rss());
        v["dossier_modele"] = json!(dir);
        writeln!(out, "{v}").expect("écriture");
        out.flush().expect("écriture");
    }
}
