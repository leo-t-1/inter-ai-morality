# Load API keys for experiment runs. Use it like this:   . ./env.sh
#
# On your own computer the keys come from .env.
# In a cloud session they come from the environment variables
# EXP_OPENAI_API_KEY and EXP_ANTHROPIC_API_KEY (set in the cloud environment).
if [ -f .env ]; then set -a; . ./.env; set +a; fi
[ -n "${EXP_OPENAI_API_KEY:-}" ] && export OPENAI_API_KEY="$EXP_OPENAI_API_KEY"
[ -n "${EXP_ANTHROPIC_API_KEY:-}" ] && export ANTHROPIC_API_KEY="$EXP_ANTHROPIC_API_KEY"
# Make sure requests go to the real provider endpoints, not a local proxy.
unset ANTHROPIC_BASE_URL ANTHROPIC_AUTH_TOKEN
export OPENAI_BASE_URL=https://api.openai.com/v1
echo "keys loaded: openai=$([ -n "${OPENAI_API_KEY:-}" ] && echo yes || echo NO) anthropic=$([ -n "${ANTHROPIC_API_KEY:-}" ] && echo yes || echo NO)"
