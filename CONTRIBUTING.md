Cómo contribuir
1. Clona el repo y crea tu rama
```bash
git clone https://github.com/TRIPULACIONES-02/<repo>.git
cd <repo>
git checkout -b feat/nombre-descriptivo
```
Convención de nombres de rama:
`feat/` — nueva funcionalidad
`fix/` — corrección de bug
`data/` — solo para Data Science, cambios en datos o modelo
2. Trabaja en tu rama
```bash
git add .
git commit -m "feat: descripción corta de lo que hiciste"
git push origin feat/nombre-descriptivo
```
3. Abre una Pull Request
Ve al repo en GitHub
Pulsa "Compare & pull request"
Rellena el template que aparece (checklist incluido)
El equipo de ciberseguridad queda asignado automáticamente como reviewer
4. Espera la revisión
Si hay comentarios → corrige en la misma rama y vuelve a hacer push, la PR se actualiza sola
Si está aprobada → merge a `main`
Reglas
Nunca hagas push directo a `main` — siempre por PR
No subas archivos `.env` ni credenciales
Una PR = una cosa concreta (no mezcles features)
