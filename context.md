# Contexto do Projeto: HealthControl

> **Localização**: `apps/HealthControl/`  
> **Tipo**: Progressive Web App (PWA) de Gestão de Saúde & Dashboard  
> **Tópico**: `topics/web-development`  
> **Submódulo Git**: `git@github.com:matosjp/HealthControl.git` (branch `main` / `master`)

---

## 1. Visão Geral

O **HealthControl** é uma aplicação progressiva (PWA) voltada para o registro e controle de métricas de saúde pessoal (pressão arterial, glicemia, peso, medicações e rotinas de acompanhamento clínico). O projeto foi desenhado para funcionamento offline via Service Workers e responsividade multiplataforma, sendo servido publicamente via **GitHub Pages**.

---

## 2. Tecnologias e Arquitetura

- **Frontend**: HTML5 Semântico, CSS3 Moderno com variáveis e tema escuro/claro, JavaScript Vanilla (ES6+).
- **Recursos PWA**: `manifest.json`, Service Worker (`sw.js`) para cache de ativos e suporte offline.
- **Backend / Ferramentas**: Scripts auxiliares em Python (`app.py`, `main.py`, `keygen.py`) com persistência em SQLite (`saude.db`).
- **Deploy**: Hospedagem autônoma através do GitHub Pages do repositório de origem.

---

## 3. Estrutura de Arquivos

- `index.html`: Interface visual completa e painel de controle da aplicação.
- `style.css`: Estilização responsiva, componentes visuais e cartões de métricas.
- `script.js`: Regras de negócio do cliente, gráficos e gerenciamento de armazenamento local (*localStorage* / *IndexedDB*).
- `sw.js`: Estratégia de cache do Service Worker para navegação offline.
- `saude.db` / `dados.json`: Estruturas de teste e persistência de dados.

---

## 4. Comandos e Operação

```bash
# Servir localmente para desenvolvimento web
npx serve .

# Ou via servidor interno do Python
python -m http.server 8080
```
