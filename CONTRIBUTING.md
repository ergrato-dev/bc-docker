# 🤝 Guía de Contribución

Cómo se escribe el contenido está en [`CLAUDE.md`](CLAUDE.md), la fuente única.

## Cómo puedes contribuir

El repositorio **no acepta pull requests externos**: se cierran automáticamente. Los aportes llegan por
issue.

| Qué | Dónde |
|---|---|
| Un comando, un Dockerfile o una explicación que falla | [Issue de bug](https://github.com/ergrato-dev/bc-docker/issues/new?template=bug_report.md) |
| Un tema, práctica o diagrama nuevo | [Issue de propuesta](https://github.com/ergrato-dev/bc-docker/issues/new?template=feature_request.md) |
| Una duda | [Issue de pregunta](https://github.com/ergrato-dev/bc-docker/issues/new?template=question.md) |
| Una vulnerabilidad | En privado: [Política de Seguridad](SECURITY.md) |

Un buen reporte dice la semana y el archivo, el comando, la salida obtenida y tu `docker version`. Una
versión que ya no existe o quedó sin soporte es un bug.

Al participar aceptas el [Código de Conducta](CODE_OF_CONDUCT.md).

## Para mantenedores

```bash
python3 scripts/verificar.py
```

Commits con [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/), en inglés y con
alcance `week-NN`: `fix(week-05): bind database port to localhost`.
