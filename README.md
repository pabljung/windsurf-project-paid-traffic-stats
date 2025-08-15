# Campaign Analytics Dashboard

Uma aplicação web moderna para análise de campanhas publicitárias em tempo real, integrando APIs do Google Ads e Meta Ads com recomendações de IA para otimização.

## 🚀 Funcionalidades

- **Dashboard Interativo**: Interface moderna com tema dark elegante e responsivo
- **Integração de APIs**: Conecta com Google Ads e Meta Ads para coleta de dados em tempo real
- **Métricas Avançadas**: Visualização de CPC, CTR, CPA, conversões e custo total
- **Filtros Dinâmicos**: Filtros por período, tipo de campanha e plataforma
- **Gráficos Interativos**: Visualizações com Chart.js para análise de performance
- **IA para Otimização**: Recomendações inteligentes para ajustes de campanhas
- **Exportação PDF**: Relatórios detalhados em PDF
- **Armazenamento de Dados**: Histórico de campanhas em banco de dados

## 🛠️ Tecnologias Utilizadas

### Backend
- **Flask**: Framework web Python
- **SQLAlchemy**: ORM para banco de dados
- **Google Ads API**: Integração com Google Ads
- **Facebook Business API**: Integração com Meta Ads
- **OpenAI API**: Recomendações de IA
- **ReportLab**: Geração de relatórios PDF

### Frontend
- **HTML5/CSS3**: Interface moderna e responsiva
- **JavaScript ES6+**: Funcionalidades interativas
- **Chart.js**: Gráficos e visualizações
- **Font Awesome**: Ícones
- **Google Fonts**: Tipografia (Inter)

## 📦 Instalação

### Pré-requisitos
- Python 3.8+
- pip (gerenciador de pacotes Python)
- Contas de desenvolvedor Google Ads e Meta Ads
- Chave API OpenAI (opcional, para IA)

### 1. Clone o repositório
```bash
git clone <repository-url>
cd campaign-analytics-dashboard
```

### 2. Crie um ambiente virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
Copie o arquivo `.env.example` para `.env` e configure suas credenciais:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais:

```env
# Flask Configuration
SECRET_KEY=sua-chave-secreta-aqui
FLASK_ENV=development

# Google Ads API Configuration
GOOGLE_ADS_DEVELOPER_TOKEN=seu-token-desenvolvedor-google-ads
GOOGLE_ADS_CLIENT_ID=seu-client-id-google-ads
GOOGLE_ADS_CLIENT_SECRET=seu-client-secret-google-ads
GOOGLE_ADS_REFRESH_TOKEN=seu-refresh-token-google-ads
GOOGLE_ADS_CUSTOMER_ID=seu-customer-id-google-ads

# Meta Ads API Configuration
META_APP_ID=seu-app-id-meta
META_APP_SECRET=seu-app-secret-meta
META_ACCESS_TOKEN=seu-access-token-meta
META_AD_ACCOUNT_ID=seu-ad-account-id-meta

# OpenAI API Configuration (opcional)
OPENAI_API_KEY=sua-chave-openai

# Database Configuration
DATABASE_URL=sqlite:///campaign_analytics.db
```

### 5. Execute a aplicação
```bash
python app.py
```

A aplicação estará disponível em `http://localhost:5000`

## 🔧 Configuração das APIs

### Google Ads API

1. Acesse o [Google Ads API Center](https://developers.google.com/google-ads/api)
2. Crie um projeto no Google Cloud Console
3. Ative a Google Ads API
4. Configure OAuth 2.0 e obtenha as credenciais
5. Solicite um Developer Token
6. Configure as credenciais no arquivo `.env`

### Meta Ads API

1. Acesse o [Facebook for Developers](https://developers.facebook.com/)
2. Crie um aplicativo
3. Adicione o produto "Marketing API"
4. Obtenha o App ID, App Secret e Access Token
5. Configure as credenciais no arquivo `.env`

### OpenAI API (Opcional)

1. Acesse [OpenAI Platform](https://platform.openai.com/)
2. Crie uma conta e obtenha uma API key
3. Configure a chave no arquivo `.env`

## 📊 Uso da Aplicação

### Dashboard Principal
- Visualize métricas gerais de todas as campanhas
- Use filtros para segmentar dados por período, plataforma ou tipo
- Analise gráficos de performance em tempo real

### Otimização com IA
1. Clique em "Optimize" em qualquer campanha
2. Ou use "Optimize All" para análise geral
3. Receba recomendações personalizadas baseadas em IA
4. Implemente as sugestões para melhorar performance

### Exportação de Relatórios
- Clique em "Export PDF" para gerar relatórios
- Relatórios incluem métricas, gráficos e recomendações
- Personalize o período e plataformas no relatório

## 🏗️ Estrutura do Projeto

```
campaign-analytics-dashboard/
├── app.py                          # Aplicação Flask principal
├── requirements.txt                # Dependências Python
├── .env.example                   # Exemplo de configuração
├── README.md                      # Documentação
├── services/                      # Serviços de integração
│   ├── google_ads_service.py      # Integração Google Ads
│   ├── meta_ads_service.py        # Integração Meta Ads
│   ├── ai_recommendations.py      # Serviço de IA
│   └── pdf_export.py              # Exportação PDF
├── models/                        # Modelos de dados
│   └── database.py                # Configuração do banco
├── templates/                     # Templates HTML
│   └── dashboard.html             # Dashboard principal
├── static/                        # Arquivos estáticos
│   ├── css/
│   │   └── dashboard.css          # Estilos CSS
│   └── js/
│       └── dashboard.js           # JavaScript do dashboard
├── utils/                         # Utilitários
│   └── auth.py                    # Autenticação
└── reports/                       # Relatórios gerados
```

## 🎨 Características do Design

### Tema Dark Elegante
- Paleta de cores moderna e profissional
- Gradientes sutis e efeitos de sombra
- Transições suaves e animações
- Ícones Font Awesome para melhor UX

### Responsividade
- Design adaptável para desktop, tablet e mobile
- Sidebar colapsável em dispositivos móveis
- Tabelas com scroll horizontal quando necessário
- Cards de métricas que se reorganizam automaticamente

### Interatividade
- Gráficos interativos com Chart.js
- Filtros em tempo real
- Modais para recomendações de IA
- Notificações toast para feedback

## 🔒 Segurança

- Variáveis de ambiente para credenciais sensíveis
- Autenticação por API key (configurável)
- Validação de entrada em todas as APIs
- Tratamento seguro de erros

## 🚀 Deploy em Produção

### Usando Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Variáveis de Ambiente para Produção
```env
FLASK_ENV=production
SECRET_KEY=chave-secreta-forte-para-producao
DATABASE_URL=postgresql://usuario:senha@host:porta/database
```

### Recomendações
- Use um banco PostgreSQL para produção
- Configure HTTPS com certificado SSL
- Use um reverse proxy (Nginx)
- Configure logs adequados
- Implemente backup do banco de dados

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

Para suporte e dúvidas:
- Abra uma issue no GitHub
- Consulte a documentação das APIs:
  - [Google Ads API](https://developers.google.com/google-ads/api)
  - [Meta Marketing API](https://developers.facebook.com/docs/marketing-apis)
  - [OpenAI API](https://platform.openai.com/docs)

## 🔄 Atualizações Futuras

- [ ] Integração com mais plataformas (LinkedIn, Twitter Ads)
- [ ] Dashboard de ROI avançado
- [ ] Alertas automáticos por email
- [ ] API REST para integrações externas
- [ ] Testes automatizados
- [ ] Docker containerization
