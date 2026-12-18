import express from "express";

const app = express();
app.use(express.json({ limit: "1mb" }));

const upstreamUrl = process.env.MODEL_API_URL;

app.get("/health", (_req, res) => {
  res.json({ ok: true, service: "buck-js", modelConfigured: Boolean(upstreamUrl), providerConfigured: Boolean(upstreamUrl) });
});

app.post("/chat", async (req, res) => {
  if (!upstreamUrl) {
    return res.status(503).json({
      error: "MODEL_API_URL is not configured",
    });
  }
  if (typeof req.body?.message !== "string" || !req.body.message.trim()) {
    return res.status(400).json({ error: "message must be a non-empty string" });
  }

  try {
    const upstream = await fetch(upstreamUrl, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        model: req.body.model || "local-default",
        prompt: req.body.message,
        stream: false,
      }),
    });
    const body = await upstream.text();
    res.status(upstream.status).type(upstream.headers.get("content-type") || "application/json").send(body);
  } catch (error) {
    res.status(502).json({ error: "Model backend unavailable", detail: String(error) });
  }
});

const port = Number(process.env.PORT || 8080);
app.listen(port, "0.0.0.0", () => console.log(`buck JS backend listening on ${port}`));

