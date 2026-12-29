import express from "express";

const port = Number(process.env.PORT ?? 3000);
const version = process.env.APP_VERSION ?? "dev";

// TODO 9: cambia items por el recurso de tu dominio, aquí y en las rutas.
// Los datos viven en memoria: se pierden al recrear el contenedor.
const items = [
  { id: 1, name: "ejemplo uno" },
  { id: 2, name: "ejemplo dos" },
];

const app = express();
app.use(express.json());

app.get("/", (req, res) => {
  res.json({ name: "s02-api", version });
});

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

app.get("/items", (req, res) => {
  res.json(items);
});

app.get("/items/:id", (req, res) => {
  const item = items.find(({ id }) => id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "not found" });
  res.json(item);
});

app.post("/items", (req, res) => {
  const { name } = req.body ?? {};
  if (typeof name !== "string" || !name.trim()) {
    return res.status(400).json({ error: "name is required" });
  }
  const item = { id: items.length + 1, name: name.trim() };
  items.push(item);
  res.status(201).json(item);
});

app.listen(port, () => {
  console.log(`API ${version} escuchando en ${port}`);
});

// TODO 10: al recibir SIGTERM, deja de aceptar conexiones y termina con código 0.
