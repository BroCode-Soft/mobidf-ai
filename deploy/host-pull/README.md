# MobiDF: CI hospedado e implantação isolada

O MobiDF é público. O CI deste repositório usa somente `ubuntu-latest`, sem segredos de produção. A prévia testa os builds OCI de backend e frontend e registra o digest local e a revisão testada. Não publica pacotes, não lê o Index privado e não inicia deploy. O fluxo legado de produção ainda não foi alterado neste PR.

## Limite de confiança

- O [Index](https://github.com/BroCode-Soft/Index) é o local dos scripts, políticas e fluxos privilegiados. Não publique o Index nem disponibilize seu conteúdo, credenciais, runner, socket Docker ou host SSH ao repositório público.
- O CI de pull request não é um canal de release. Para uma futura entrega, um fluxo hospedado separado, restrito a um commit aprovado em referência protegida, publica imagens em GHCR e gera atestação de proveniência. Um digest calculado localmente na prévia não substitui o digest retornado pelo push.
- A implantação é iniciada **no Index privado** após revisão. A entrada é um conjunto de dados: revisão completa, execução autorizada e digests imutáveis de backend/front. O Index valida namespace, repositório, workflow assinante, referência protegida, revisão e atestação de cada imagem; falha se não corresponderem. Fixe os valores no manifesto revisado, sem usar artefatos de PR nem `workflow_run` de confiança implícita.
- Use nomes GHCR de um segmento compatíveis com o publicador central: `ghcr.io/brocode-soft/mobidf-ai-backend@sha256:…` e `ghcr.io/brocode-soft/mobidf-ai-frontend@sha256:…`. O publicador do Index define e valida a configuração de execução; não faz checkout nem executa scripts da origem pública no host.
- Mantenha credenciais apenas no ambiente de implantação privado ou no host. Sem valores em logs, artefatos ou arquivos `.env.production` persistentes no runner. O [PR #2](https://github.com/BroCode-Soft/mobidf-ai/pull/2) trata os diagnósticos do fluxo legado separadamente; não leia nem reproduza seus logs antigos.

## Antes do corte

1. Descubra o volume e a versão do PostgreSQL/PostGIS, as extensões, a rede de aplicação e as portas atuais. Faça backup e teste a restauração em réplica; não execute operações destrutivas ou reconfigure o banco existente por tentativa.
2. Planeje banco gerenciado separadamente do publicador ou migração para armazenamento aprovado. O caminho padrão do PostGIS não coincide com os mounts permitidos e a composição atual excede a cota do host. Dimensione consumo real e teste com montagem restrita.
3. Verifique conexões, integridade dos dados, leitura/escrita da aplicação, endpoint público e rollback de imagens. Migrações de esquema exigem processo próprio.
4. Só retire o deploy legado após validar o corte e obter autorização de produção. Não há mudança de servidor, pacotes ou acesso ao Index neste PR.
