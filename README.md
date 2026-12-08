# AI Wrapped

> **AI agent:** read [`AGENTS.md`](AGENTS.md) and follow it step by step.

A "Wrapped" style vertical video (9:16, MP4) about how **you** used your AI assistant this year:
how many messages you typed, your favourite words, your busiest hour, what you built, and the
title your AI gives you. Works with any AI that has a shell (Claude Code, Codex, Gemini CLI and
similar), in Indonesian or English.

[Bahasa Indonesia](#bahasa-indonesia) · [English](#english)

---

## Bahasa Indonesia

### Cara pakai

1. Buka AI agent kamu (yang bisa menjalankan perintah di komputer, misalnya Claude Code).
2. Tempel pesan ini di obrolan:
   `Bikinin video AI Wrapped aku pakai https://github.com/afiqfiles-max/ai-wrapped`
3. Jawab beberapa pertanyaan singkat dari AI-nya.
4. Kalau mau, kirim logo AI kamu dan beberapa screenshot kerjaan langsung di obrolan.
5. Tunggu videonya jadi, lalu pasang di story.

Kamu nggak perlu mengetik perintah apa pun. AI-nya yang memasang, membaca riwayat, dan merender.

### Angkanya dari mana?

AI-mu membaca riwayat obrolan kalian di komputer ini dulu. Kalau nggak ada, dia minta file ekspor
resmi (ChatGPT, Claude.ai, Gemini punya menu ekspor data). Kalau itu juga nggak ada, angkanya diisi
dari obrolan dengan kamu, dan videonya diberi tanda **"versi kira-kira"**.

Slide yang datanya nggak ada akan dilewati. Riwayat pendek berarti video lebih pendek.

### Privasi

- Pesan asli kamu nggak ditampilkan. Kutipan di video berupa ringkasan pendek yang kamu setujui dulu.
- Nama proyek disensor otomatis (`Re**pe Fi**er`).
- Semua berjalan di komputer kamu. Repo ini nggak mengirim data ke mana pun (telemetri HyperFrames dimatikan di skripnya).

### Batasan

- Butuh AI agent yang bisa menjalankan perintah (shell). AI yang hanya bisa ngobrol di web
  belum bisa merender video sendiri.
- Butuh Node.js 22+, ffmpeg, Python 3, dan RAM kosong sekitar 2 GB.
- Waktu render: sekitar 15 menit untuk video 47 detik di server 2 inti (diukur). Komputer dengan inti lebih banyak biasanya lebih cepat, tapi belum diukur.

---

## English

### How to use

1. Open your AI agent (one that can run commands on your computer, like Claude Code).
2. Paste this into the chat:
   `Make my AI Wrapped video with https://github.com/afiqfiles-max/ai-wrapped`
3. Answer a few short questions.
4. Optional: drop your AI's logo and a few screenshots of your work into the chat.
5. Wait for the video, then post it.

You never type a command. Your AI installs, reads the history and renders.

### Where do the numbers come from?

Your AI reads your chat history on this computer first. If there is none, it asks for the official
export (ChatGPT, Claude.ai and Gemini all have a data export). If that is missing too, the numbers
come from a short chat with you and the video is marked **"rough cut"**.

Slides without data are skipped, so a short history makes a shorter video.

### Privacy

- Your raw messages are never shown. The quote is a short paraphrase you approve first.
- Project names are censored automatically (`Re**pe Fi**er`).
- Everything runs on your computer. This repo sends nothing anywhere (HyperFrames telemetry is switched off in its scripts).

### Limits

- Needs an AI agent with a shell. Web-only chat AIs cannot render the video themselves.
- Needs Node.js 22+, ffmpeg, Python 3 and about 2 GB of free RAM.
- Render time: about 15 minutes for a 47-second video on a 2-core server (measured). Machines with more cores are usually faster; not measured yet.

---

Music, fonts and sound effects are free licences, listed in [`CREDITS.md`](CREDITS.md).
Not affiliated with Spotify or any AI company. Code: MIT.
