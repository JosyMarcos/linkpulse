# 🔗 LinkPulse

SaaS de inteligência de links com monitoramento de uptime, encurtador com analytics e relatórios PDF agendados.

## Stack

- **Backend:** Django 4.2 + PostgreSQL
- **Tasks:** Celery + Redis + Celery Beat
- **Pagamento:** Stripe (checkout, webhooks, planos)
- **PDF:** WeasyPrint
- **Frontend:** Django Templates + Tailwind CSS
- **Deploy:** Railway

## Funcionalidades

### Planos Free / Pro
| Feature | Free | Pro |
|---|---|---|
| URLs monitoradas | 5 | 50 |
| Links curtos | 10 | Ilimitado |
| Intervalo de verificação | 60 min | 5 min |
| Alertas email | ✗ | ✓ |
| Relatórios PDF agendados | ✗ | ✓ |
| Histórico | 7 dias | 90 dias |

### Monitor de Uptime
- Verifica URLs periodicamente via Celery Beat
- Abre e resolve incidentes automaticamente
- Histórico de checks com tempo de resposta

### Encurtador de Links
- Gera códigos únicos de 6 caracteres
- Registra cliques com IP, user agent e referer
- Dashboard com total de cliques por link

### Relatórios PDF
- Gerados via WeasyPrint
- Agendamento diário, semanal ou mensal
- Enviados por email (plano Pro)

### Pagamento com Stripe
- Checkout Session para upgrade Pro
- Webhooks para sincronizar status da assinatura
- Enforcement automático de limites por plano

## Como rodar localmente

```bash
git clone https://github.com/JosyMarcos/linkpulse
cd linkpulse

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edite o .env com suas credenciais

python3 manage.py migrate
python3 manage.py seed_plans
python3 manage.py createsuperuser
python3 manage.py runserver
```

Em outro terminal:
```bash
source .venv/bin/activate
celery -A config worker --loglevel=info
```

## Variáveis de ambiente

```
SECRET_KEY=
DEBUG=True
DB_NAME=linkpulse
DB_USER=postgres
DB_PASSWORD=postgres
REDIS_URL=redis://localhost:6379/0
STRIPE_PUBLIC_KEY=
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=
```