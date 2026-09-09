# HealthControl — Contexto do Projeto

## 1. Visão Geral e Propósito
O **HealthControl** é uma aplicação web progressiva (PWA) e painel pessoal para monitoramento holístico de saúde, nutrição e bem-estar. O sistema centraliza o controle de ingestão calórica e macronutrientes, histórico de peso corporal, consumo diário de água, cronograma de exercícios físicos e registros de dietas com base em metas personalizadas.

---

## 2. Pilha Tecnológica
- **Backend / Persistência**: Python 3 com SQLite (`saude.db`), scripts de inicialização e carga de dados (`main.py`, `app.py`).
- **Frontend**: Single Page Application (SPA) em Vanilla HTML5, CSS3 moderno e JavaScript nativo (`index.html`, `style.css`, `script.js`).
- **Recursos PWA**: Service Worker (`sw.js`) para suporte offline e manifesto de aplicação (`manifest.json`, ícones PNG).

---

## 3. Estrutura de Diretórios e Arquivos-Chave

```text
HealthControl/
├── index.html          # Interface principal com dashboards de calorias, água e exercícios
├── style.css           # Estilos e design system responsivo
├── script.js           # Lógica do cliente, manipulação do DOM e persistência local
├── sw.js               # Service Worker para cache e funcionamento offline
├── manifest.json       # Manifesto PWA com configurações de instalação
├── main.py             # Script de inicialização e criação do schema SQLite (saude.db)
├── app.py              # Ponto de entrada do servidor/aplicação Python
├── keygen.py           # Utilitário para geração de chaves criptográficas/segurança
├── dados.json          # Seed inicial com catálogo de dietas e alimentos pré-configurados
└── saude.db            # Banco de dados SQLite local
```

---

## 4. Esquema de Dados (SQLite: `saude.db`)
- `alimentos`: Registros de itens consumidos (`id`, `nome`, `calorias`, `proteinas`, `carboidratos`, `gorduras`, `slot`, `qty`).
- `dietas`: Planos alimentares cadastrados (`id`, `objetivo`, `nome`, `descricao`).
- `exercicios`: Atividades físicas e gasto energético estimado (`id`, `objetivo`, `nome`, `calorias_queimadas`).
- `metas`: Parâmetros do usuário (`id`, `gasto_calorico`, `peso_atual`, `peso_meta`, `agua_meta`, `objetivo`).

---

## 5. Como Executar e Desenvolver
1. **Inicialização do Banco de Dados**:
   ```bash
   python main.py
   ```
2. **Execução Local**:
   - Abrir o arquivo [index.html](file:///d:/Workspaces/HealthControl/index.html) diretamente no navegador ou via servidor estático (ex.: `python -m http.server 8000`).

---

## 6. Estado Atual e Pontos de Atenção
- O frontend opera de forma autônoma com armazenamento local e pode ser sincronizado com a base SQLite.
- Suporta instalação como PWA em dispositivos móveis e desktops.
