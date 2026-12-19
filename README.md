# Egatari samples / Egatari のサンプル

Samples of [Egatari](https://egatari.org/spec/) files, each one a pair: **the request you give an AI chatbot such as ChatGPT, Gemini or Claude** and **the Egatari file it produced**, made with [Egatari Studio](https://github.com/egatari/egatari-studio) and the [parts library](https://github.com/egatari/components). Play them in the browser: <https://egatari.org/gallery/>

Egatari のサンプル集。1 つのサンプルは「対話型の生成AI（ChatGPT・Gemini・Claude など）への指示」と「それで作成した Egatari ファイル」の組です。ブラウザでそのまま再生できます：<https://egatari.org/gallery/>

Status: the built samples are attached to GitHub Releases (`samples-v0.6.9` and later; files in the Egatari 1.0 format from `samples-v0.7.0`), each with a `SHA256SUMS` file to check them. Get them from the [latest release](https://github.com/egatari/examples/releases/latest).
今の状態：ビルドしたサンプルは GitHub の Release（`samples-v0.6.9` 以降。Egatari 1.0 の形のファイルは `samples-v0.7.0` から）に添付しています。どの Release にも、確かめるための `SHA256SUMS` があります。[最新の Release](https://github.com/egatari/examples/releases/latest) から受け取れます。

Get a file: the built files (`.ega.html`) are not kept in this repository. Download them from the [Releases](https://github.com/egatari/examples/releases), or build one from its folder with `npx egatari@0.7.x build --portable lessons/<name>` (Egatari Studio v0.7.0 or later, for the 1.0 format).
ファイルの受け取り方：ビルドしたファイル（`.ega.html`）はこのリポジトリに置いていません。[Releases](https://github.com/egatari/examples/releases) から受け取るか、フォルダから `npx egatari@0.7.x build --portable lessons/<名前>` でビルドしてください（1.0 の形にするには Egatari Studio v0.7.0 以降）。

Not in the releases: `etax-howto` (a draft of a guide to an online tax filing; the guide is published separately) and `cm-30s`, `cm-30s-learner`, `intro-video` (sources of short videos, not samples to play).
リリースに入れていないもの：`etax-howto`（オンラインの確定申告の操作ガイドの下書き。ガイドは別に公開する）と、`cm-30s`・`cm-30s-learner`・`intro-video`（短い動画の元で、再生するサンプルではない）。

The request in each sample's `sample.json` (used by Studio's "Make one based on this sample") was written afterwards as an example: these samples were made from plans, not from that one request.
各サンプルの `sample.json` にある AI への指示（Studio の「このサンプルを参考に作る」で使う）は、後から例として書いたものです。サンプルはその 1 つの指示からではなく、計画から作成しました。

License: samples CC BY 4.0, scripts MIT ([LICENSE.md](LICENSE.md)).
