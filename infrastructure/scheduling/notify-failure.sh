#!/bin/bash
# Called by systemd after every run; warns only when the run failed.
[[ "${SERVICE_RESULT:-success}" == success ]] && exit 0
exec notify-send --urgency=critical --app-name='AWS Builder Agent' \
    'A execução de hoje falhou' \
    'Acesse o AWS Builder Center manualmente para não perder o dia. Detalhes: journalctl --user -u aws-builder-agent.service'
