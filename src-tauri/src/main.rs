# src-tauri/src/main.rs
// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::Manager;

fn main() {
  tauri::Builder::default()
    .setup(|_app| {
      // Backend is started via desktop_launcher.py before Tauri launch
      // Future: add sidecar command to spawn Python backend automatically
      Ok(())
    })
    .run(tauri::generate_context!())
    .expect("error while running tauri application");
}