# MobiDF: migração para pull de imagens no host (rascunho)

O repositório é público. CI roda apenas no GitHub-hosted; não habilitar este repositório no grupo do runner privado, nem abrir SSH ou o daemon Docker do host a workflows públicos.

## Implementado nesta proposta

- Workflow de prévia isolado na branch exata `chore/mobidf-host-pull`: usa GitHub-hosted, não usa segredos de produção, não publica pacotes ou artefatos e não toca no servidor. Verifica o manifesto OCI local de cada imagem.
- Validador de entrada executável (`python3 deploy/host-pull/validate_release.py < manifesto.json`) e testes (`python3 -m unittest discover -s deploy/host-pull -p 'test_*.py' -v`). Recebe no máximo 4 KiB e aceita somente o repositório, um commit completo e duas referências exatas por digest, sem comandos, opções de Compose ou segredos. **Validação sintática não é autorização nem valida proveniência.**
- O workflow de produção não foi modificado; a prévia não dispara deploy.

## Sequência de corte, antes de autorizar produção

1. Configure uma branch de release protegida. No workflow GitHub-hosted autorizado, publique cada imagem em GHCR e obtenha o digest retornado pelo build/push. Publique o manifesto não secreto com as propriedades `schema_version: 1`, `repository: BroCode-Soft/mobidf-ai`, `commit` (40 hex), `backend_image` e `frontend_image` (refs `ghcr.io/brocode-soft/mobidf-ai/mobidf-{backend,frontend}@sha256:…`). Os digests OCI da prévia não foram publicados e não servem para deploy.
2. Inicialmente, mantenha solicitação/aprovação local: operador compara o workflow e commit esperados com os digests publicados e coloca o manifesto numa pasta controlada por root. Quando houver autorização verificável por política e proveniência, o host pode consultar outbound via credencial GHCR somente leitura se os pacotes não forem públicos. Não use token pessoal amplo nem senhas do banco no manifesto.
3. Antes de trocar o runtime, inventarie no host o projeto Compose atual, nomes exatos dos volumes, rede, portas que o proxy realmente usa e configuração de bancos. Faça backup validado do PostgreSQL e preserve os volumes/binds existentes; não execute `down -v`. A composição atual depende de SQL local para inicialização, usa tags mutáveis e mistura `build` com imagens prontas; não a invoque como root a partir de um checkout alterável pelo runner. Instale uma cópia revisada de propriedade de root, eliminando `build`/tags de aplicações e recebendo os dois digests como dados.
4. Forneça credenciais localmente com acesso restrito (por exemplo, credenciais systemd ou arquivo montado no momento da inicialização), sem imprimir valores, sem reutilizar a workspace do runner e sem persistir `.env.production` na workspace. Este repositório legado tem comandos que podem expor partes de valores em saída de job: verifique somente como operador autorizado e planeje rotação, independentemente da migração.
5. O serviço local deve travar deploys concorrentes, manter o par de digests anterior, executar Compose com projeto, arquivos e rede fixos, aguardar saúde real de DB/API/UI e reverter as imagens diante de falha. Reversão de esquema do banco é uma operação independente. Não conceda Docker, sudo aberto ou execução de script de repo ao runner. Teste tudo contra uma réplica não produtiva, então retire o job legado durante a janela de corte.

Nenhum script deste rascunho instala o controlador, altera host, concede permissões ou executa deploy.
