# PROJECT HANDOFF — Project Zohar PT-BR

> **Documento principal de continuidade do projeto.** Leia este arquivo inteiro antes de alterar qualquer coisa. Ele registra a finalidade do fork, as regras que não podem ser quebradas, o histórico técnico relevante, o estado real do código, os testes e a próxima ordem de trabalho.
>
> Última atualização: **31/12/2026**  
> Branch documentada: `work/ptbr-compat`  
> Repositório: [mYagoSec/project-zohar-ptbr](https://github.com/mYagoSec/project-zohar-ptbr)

---

## 1. Para que este projeto existe — nossa finalidade

Este é o fork pessoal do usuário do [Project Zohar](https://github.com/OpokXeno/project-zohar), um port para PC da trilogia **Xenosaga de PlayStation 2**.

O objetivo não é criar outro emulador, reimplementar o Project Zohar do zero ou transformar o projeto em um port genérico. Queremos partir do código original do Project Zohar e concluir a **integração técnica da tradução brasileira que já existe na ISO local de Xenosaga Episode I** — sem retraduzir o jogo — mantendo o máximo possível das funcionalidades, correções, desempenho e compatibilidade do projeto upstream. O histórico da branch contém investigações e testes de outros episódios, mas eles não fazem parte do objetivo ativo desta fase.

### Objetivo atual — concluir exclusivamente o Episode I

O único objetivo ativo é entregar uma versão Windows x86_64 do Project Zohar capaz de converter, iniciar e executar **Xenosaga Episode I com todo o conteúdo PT-BR que já existe na ISO local do usuário visível no jogo recompilado**, aproveitando os recursos oficiais de conversão e modificação do Zohar. A ISO traduzida é a fonte de verdade: recuperar e integrar o que já está traduzido, sem criar traduções novas.

O projeto será considerado concluído quando:

1. A ISO USA do Episode I usada pelo usuário converter sem falhas e produzir os packs principais e de renderização válidos, sem contornar verificações de integridade.
2. **Todo texto PT-BR existente no executável/overlays da ISO traduzida** for recuperado, mapeado para as tabelas equivalentes do port, codificado com codec/fontes corretos e instalado como mod Zohar validado, preservando o conteúdo original da tradução.
3. Os diálogos, cenas, mensagens, tabelas de dados e demais textos visíveis que já estejam traduzidos na ISO forem preservados pelo conversor ou integrados ao port, conforme a origem de cada recurso, preservando comandos, placeholders, limites de células e caracteres. Não preencher lacunas com tradução manual: conteúdo que já não esteja traduzido na ISO permanece como no jogo original.
4. As fontes/glyphs e os recursos gráficos que a tradução realmente modifica — incluindo imagens e texturas — forem identificados e integrados a partir da própria ISO quando necessário, sem redesenhar ou recriar conteúdo que já existe nela.
5. zmod diff e zmod check aprovarem o mod; a conversão e uma sessão real do Episode I forem testadas nos pontos relevantes (início, menus, exploração, diálogos, combate e demais sistemas que usem tabelas traduzidas).
6. O pacote Windows x86_64 final estiver documentado, reproduzível e sem regressões conhecidas introduzidas pelo fork.

A conclusão é medida **somente pelo Episode I**. Não é necessário concluir a trilogia para fechar esta etapa.

### Trabalho adiado ou fora do escopo

- **Episode II:** adiado. Não ampliar agora o suporte à tradução, conversão ou validação do X2. Retomaremos quando o usuário estiver perto de começar a jogar Episode II.
- **Episode III:** fora do escopo atual. Já foi identificada uma tradução PT-BR distribuída como mod .zpk para Project Zohar; não vamos recriar nem portar essa tradução. Só voltaremos ao tema se, quando o usuário chegar ao episódio, surgir uma lacuna concreta.
- **RecompLauncher:** não é um objetivo independente nem requisito para concluir a tradução. Manter somente o que já existe e fazer a integração local mínima caso o usuário realmente precise dela para iniciar a build.
- Alterações antigas de X2/X3 já presentes na branch são parte do histórico técnico. Não removê-las sem motivo, mas também não criar novas frentes de trabalho para esses episódios nesta fase.

### O que não queremos

- Não queremos recomeçar do zero nem substituir o Project Zohar.
- Não queremos modificar o repositório original `OpokXeno/project-zohar`.
- Não queremos fazer merge na branch `main` do fork, nem em qualquer branch de distribuição, sem aprovação explícita do usuário.
- Não queremos publicar uma release, criar uma entrada no catálogo público do RecompLauncher ou enviar o fork para esse catálogo sem pedido explícito.
- Não queremos remover verificações, ignorar erros de conversão ou aceitar dados corrompidos apenas para fazer uma ISO passar.
- Não queremos sacrificar estabilidade, integridade dos dados, desempenho ou compatibilidade para acelerar o desenvolvimento.
- Não queremos incluir, hospedar ou distribuir ISOs, dados extraídos dos jogos, arquivos de jogos protegidos por direitos autorais, BIOS ou firmware. Os testes com discos reais usam arquivos fornecidos pelo usuário e que ele tenha direito de utilizar.

---

## 2. Repositórios e regras de branch

| Papel | Repositório/branch |
|---|---|
| Projeto original (somente leitura) | `OpokXeno/project-zohar` |
| Nosso fork | `mYagoSec/project-zohar-ptbr` |
| Branch principal sincronizada com upstream | `main` |
| Branch de desenvolvimento deste projeto | `work/ptbr-compat` |
| Documento principal | `PROJECT_HANDOFF.md` |

### Regras obrigatórias

- Todo o nosso desenvolvimento acontece em `mYagoSec/project-zohar-ptbr`, na branch `work/ptbr-compat`.
- Trate `main` como espelho do upstream. Não faça commits de desenvolvimento nela.
- **Não faça merge, rebase destrutivo, force-push ou troca da base da branch sem necessidade e sem autorização.** Não publique releases.
- Nunca faça alterações no repositório upstream.
- Faça mudanças coesas, preferencialmente em blocos maiores, mas com testes proporcionais ao risco. Não transforme “bloco grande” em uma mudança sem validação.
- Preserve funcionalidades, correções e arquitetura existentes. Antes de alterar um subsistema, entenda como ele se conecta ao resto do jogo.
- Antes de encerrar uma etapa importante, atualize este documento no próprio fork.

### Verificação upstream no início de cada sessão

Antes de implementar qualquer nova tarefa:

1. Verifique a página de releases do upstream.
2. Confira tags, branch `main` e commits posteriores à base do nosso trabalho.
3. Compare o upstream com a nossa base de desenvolvimento.
4. Se houver release ou correção relevante nova, avalie e porte-a para `work/ptbr-compat` antes de seguir. Preserve nossas alterações e teste as integrações.
5. Registre no handoff qual versão/commit do upstream foi conferida e se houve sincronização.

Links:
- [Releases do Project Zohar](https://github.com/OpokXeno/project-zohar/releases)
- [Branch main do upstream](https://github.com/OpokXeno/project-zohar/tree/main)
- [Nossa branch de trabalho](https://github.com/mYagoSec/project-zohar-ptbr/tree/work/ptbr-compat)

---

## 3. Base upstream e estado das branches

Na verificação de **21/12/2026**:

- A última release oficial encontrada era **0.4.1**, publicada em 20/12/2026.
- O upstream `main` estava no commit `edad942ec37448c0740d9e282a8aaea24f88583e`.
- O commit anterior relevante, `621647e8724b1f28a4fe2bc509e228e24e83d421`, corrige um problema em que as telas de Save/Load do Episode II e a verificação de dados do Episode I podiam ficar presas em “Checking save data”.
- A release 0.4.1 inclui essa correção do Episode II. A release 0.4.0 trouxe melhorias amplas de desempenho, frame pacing, carregamento e outras áreas.
- A branch `main` do nosso fork estava no mesmo commit upstream `edad942ec37448c0740d9e282a8aaea24f88583e`.
- A comparação mais recente confirmou que `work/ptbr-compat` está à frente de `main` e **0 commits atrás**, sem atualizações do upstream pendentes. A contagem exata de commits à frente varia com os commits de manutenção deste fork e deve ser consultada novamente em cada sessão.
- O último commit de implementação antes do bloco de documentação era `317df0f73385892fbdab03e14d2cc8f260a5de41`. Os commits posteriores desta etapa documentaram o projeto e ajustaram o workflow para priorizar Windows x86_64.

Isso é um registro histórico, não uma afirmação permanente. Refaça a verificação upstream em cada nova sessão.

---

## 4. Problema técnico que motivou o trabalho

### Erro reproduzido no Episode I

Durante a conversão de Xenosaga Episode I, o usuário encontrou:

```text
The conversion failed.
(packed file does not expand to its directory size: data\char\citi\bar_m.xtx)
```

O erro foi reproduzido em dois cenários diferentes:

1. Uma ISO de Episode I já traduzida para PT-BR.
2. Uma ISO americana original, na qual o usuário aplicou o patch xdelta PO.B.R.E./TransXeno.

Isso indica que o problema não depende apenas de uma única imagem pré-traduzida específica. Ainda **não** prova se a causa está no conteúdo ARX, no cabeçalho, no diretório do arquivo, em truncamento ou em uma peculiaridade do patch.

### Como a conversão funciona

O arquivo afetado é `data\char\citi\bar_m.xtx`, uma entrada da estrutura de arquivos do disco de Episode I.

O fluxo relevante é:

1. O conversor lê os grupos de arquivos/arquivos de archive do disco.
2. Entradas marcadas como compactadas podem conter dados no formato proprietário ARX.
3. O conversor expande o ARX para escrever os dados no `main.zpk`.
4. Depois de gerar o pack principal, o conversor cria o `render.zpk`, decodificando texturas, modelos e fontes em estruturas que o renderer do Zohar pode usar.

Antes das mudanças recentes, uma mesma mensagem de erro cobria duas situações distintas:
- o decoder ARX não conseguia expandir o stream;
- o decoder expandia, mas o tamanho final não correspondia ao tamanho declarado pelo diretório do archive.

Não era possível distinguir esses cenários pelo relatório antigo.

---

## 5. Trabalho já implementado na branch

**Atenção: “implementado/commitado” não significa “validado por execução”.** Os testes abaixo ainda precisam ser executados no CI. Consulte a seção 7.

### 5.1 Diagnóstico ARX — infraestrutura compartilhada, com prioridade no Episode I

Foi melhorado o diagnóstico nos conversores:

- `games/x1/convert/x1_convert.cpp`
- `games/x2/convert/x2_convert.cpp`

Os relatórios agora procuram mostrar:
- motivo específico da falha;
- tamanho armazenado informado pelo diretório do archive;
- tamanho compactado declarado no cabeçalho ARX;
- tamanho expandido declarado no cabeçalho ARX;
- tamanho expandido efetivamente produzido, quando houver;
- quantidade de palavras lidas além do fim do stream, quando aplicável.

O objetivo é comparar os campos sem remover a verificação de integridade.

### 5.2 Classificação de erros na biblioteca ARX compartilhada

Arquivos:
- `engine/include/engine/zgc_arx.h`
- `engine/convert/zgc_arx.cpp`

Foi introduzido `zgc::ArxError`, com as categorias:

- `None`
- `InvalidHeader`
- `ExpandedSizeTooLarge`
- `InvalidCode`
- `TruncatedStream`

Também foram acrescentados:
- `zgc::arx_error_name()`, para obter um nome legível do motivo;
- `zgc::arx_packed_size()`, para ler o tamanho compactado declarado no cabeçalho;
- parâmetro opcional de falha em `zgc::arx_expand()`.

O decoder continua limitando o tamanho expandido a 64 MiB. O comportamento especial que permite ler zeros depois do fim do stream continua limitado ao caminho que fornece `past_end`, com o limite que já existia no decoder. A classificação não deve alterar a aceitação/rejeição de dados válidos ou inválidos.

### 5.3 Testes ARX e conversão do Episode I

Arquivo principal:
- `tests/test_x1_convert.cpp`

Foram acrescentados ou ajustados testes para:
- round-trip do tamanho compactado declarado no cabeçalho;
- stream truncado;
- cabeçalho inválido;
- tamanho de saída acima do limite de 64 MiB;
- código de prefixo inválido;
- diferença entre o tamanho expandido e o tamanho declarado pelo diretório;
- diagnóstico distinto entre falha de decodificação e divergência de tamanho.

### 5.4 Teste sintético do conversor do Episode II — registro histórico

Arquivos:
- `tests/test_game_convert.cpp`
- `games/x2/convert/x2_convert.cpp`

O fixture de disco sintético foi ampliado para gerar uma entrada compactada com o formato de diretório apropriado. Foi acrescentado um teste de conversão do Episode II que usa um stream ARX válido, mas declara um tamanho expandido divergente no diretório.

O comportamento particular do conversor do Episode II foi preservado: ele só tenta expandir quando o payload marcado como compactado também é reconhecido como ARX pelo cabeçalho. Não generalizar a regra do Episode I para o Episode II sem evidência e testes.

### 5.5 Auditoria do parser XTX e do render pack

Arquivos relevantes:
- `engine/include/engine/zgc_xtx.h`
- `engine/convert/zgc_xtx.cpp`
- `games/x1/convert/x1_xtx.h`
- `games/x1/convert/x1_texture_twin.cpp`
- `tests/test_x1_gsmem.cpp`
- `tests/test_x1_texture_twin.cpp`

Foi confirmado que `games/x1/convert/x1_xtx.h` inclui o parser compartilhado, e não implementa uma cópia independente do formato.

Os testes existentes já cobrem:
- XTX válido, leitura e upload das imagens;
- cabeçalho/magic inválidos;
- divergência entre o tamanho declarado no cabeçalho e o tamanho do arquivo;
- arquivos truncados;
- tabela e retângulos fora dos limites;
- tamanho de pacote que excede o arquivo;
- payload insuficiente para os pixels;
- dimensões vazias;
- offsets de VRAM inválidos;
- cabeçalho de transferência inválido;
- geração de texture twins com dados sintéticos.

A documentação `docs/x1/conversion.md` foi atualizada para indicar que o parser XTX é compartilhado e para explicar a nova informação exposta pelo decoder ARX.

**Conclusão desta auditoria:** não há evidência, até agora, para enfraquecer a validação XTX. O erro confirmado ocorre antes, durante a expansão ARX na geração do pack principal. Se a geração do `main.zpk` passar e o `render.zpk` falhar depois, deve-se capturar e investigar essa nova falha separadamente.

### 5.6 RecompLauncher — integração local

Arquivos:
- `recomplauncher.json`
- `cmake/Package.cmake`
- `tools/ci/legal_scan.py`
- `docs/guide/building.md`
- `app/package/README.txt.in`

O manifesto local usa o formato 1 do RecompLauncher e chama `zohar.exe` no Windows ou `zohar` nos outros sistemas desktop.

A integração foi planejada para o RecompLauncher iniciar o Zohar. A conversão e a escolha do disco continuam sendo responsabilidade do launcher original do Zohar.

O pacote foi preparado para instalar `recomplauncher.json` ao lado do executável e a allowlist da auditoria legal foi atualizada para permitir esse arquivo.

**Não enviar este projeto ao catálogo público do RecompLauncher.** A integração ainda não foi testada em uma sessão real do aplicativo.

### 5.7 Workflow de build manual do GitHub Actions

Arquivo:
- `.github/workflows/ci.yml`

O workflow mantém o gatilho automático `push` exclusivamente para `work/ptbr-compat`, ignorando mudanças limitadas a `PROJECT_HANDOFF.md`, `PROJECT_CONTEXT.md` e `docs/**`. Também possui `workflow_dispatch`, sem gatilho de tag.

**Matriz real verificada no YAML atual:**
- `windows-x86_64` em `windows-2022`: build e pacote da plataforma-alvo do projeto.
- `linux-x86_64` em `ubuntu-24.04`: job complementar necessário porque parte dos testes de regressão vinculados ao código do jogo usa recursos do GNU linker indisponíveis no Windows. O job atualmente também configura, compila e produz artefato Linux; esse artefato não é o alvo de distribuição deste fork.
- Não há runner macOS na matriz. Existem etapas condicionais macOS no YAML que não são executadas por esta matriz.

O input `target` do disparo manual oferece apenas `windows-x86_64`; o input `publish` tem padrão `false`. A job `release` só pode publicar em uma execução manual com `publish=true` e uma `tag` informada. Não iniciar esse fluxo sem pedido explícito.

Os dois jobs executam configure, build, CTest e preparação de artefato. O filtro de CTest inclui `test_text_forms`, `test_zv_filter`, `test_x1_archive`, `test_x1_convert`, `test_x1_battle_sound_data`, `test_game_convert`, `test_x2_sound`, `test_x2_objx`, `test_x2_render`, `test_x1_gsmem`, `test_x1_texture_twin`, `test_x1_render_pack`, `test_x1_font_hd_shadow`, `test_x1_text_overflow`, `test_x1_fixed_text_tables`, `test_x1_uml_picture_resolver`, `test_zmod_tool`, `test_zr_image_replace_default`, `test_settings`, `test_settings_rows`, `test_zstep`, `test_zrt` e `legal_scan_archive`. Os dois últimos testes de clock foram adicionados ao filtro em 29/12/2026 porque o porte de sincronização de voz/frame depende dessas regressões; anteriormente estavam definidos no CMake, mas não eram selecionados pelo CTest do workflow.

O job `release` permanece separado dos artefatos internos do Actions. Nesta etapa, não foi solicitada nem criada qualquer GitHub Release.
---

## 6. Tradução brasileira e como tratá-la — escopo ativo: Episode I

### Episode I

#### Diretriz principal do usuário — recuperar a tradução existente, não retraduzir (22/12/2026)

O usuário esclareceu explicitamente que **não quer uma nova tradução do jogo**. A tradução PT-BR já existe na ISO que ele possui; o esforço de tradução manual seria enorme e desnecessário. O resultado desejado é tornar **100% do conteúdo que já está traduzido nessa ISO visível dentro do Project Zohar recompilado**.

Regras obrigatórias desta fase:
- Tratar a ISO local traduzida como fonte de verdade para textos, fontes, glyphs, imagens e texturas.
- Recuperar, mapear, converter e integrar os dados PT-BR que já estão presentes na ISO. Não redigir, completar, adaptar ou retraduzir diálogos/menus por conta própria.
- Se determinada linha, tela ou recurso não estiver traduzido na ISO, manter o conteúdo original. O escopo é 100% da tradução existente, não 100% do jogo traduzido.
- Preservar literalmente conteúdo, IDs, controles de script/fontes, placeholders, bytes especiais e recursos visuais. As conversões necessárias devem mudar somente o formato/representação exigidos pelo port.
- Não usar heurísticas de português como fonte de tradução nem como porcentagem de cobertura. Elas servem apenas para triagem; a presença/ausência deve ser verificada no dado de origem e no resultado convertido.
- Não criar substitutos textuais para itens marcados como hide/lock nem liberar essas flags em lote. Só reconsiderar uma linha após provar que ela contém conteúdo PT-BR realmente visível ao jogador e que possui mapeamento estrutural inequívoco.
- Distinguir recursos já preservados automaticamente pelo conversor daqueles que a recompilação substitui ou não carrega. Não gerar overrides redundantes para diálogos que já chegam corretamente da ISO.

#### Modelo de cobertura — o que precisa atravessar a recompilação

1. **Volumes de cena (data/scene/*.evt)**: o texto dos diálogos está nos próprios volumes de roteiro. A documentação do Zohar indica que esses recursos chegam pelo disco convertido; confirmar que os dados localizados são preservados, sem tratar cada sinal do ledger como texto faltando.
2. **Texto do programa (executável/overlays)**: menus, batalha, título/terminal e minijogos são tabelas da implementação nativa do port, cuja base é inglesa e não recebe automaticamente as strings do executável original do PS2. O bridge ELF/overlay → tabela Zohar é necessário para recuperar essas strings da ISO traduzida.
3. **Tabelas binárias de dados**: terminal, guia, locais de save, textos de segmentos e itens de evento são tabelas extraídas dos arquivos de dados. Verificar por tabela quais conteúdos já são mantidos pelo pack convertido e quais precisam de um mod de dados; não retraduzir nem alterar campos numéricos sem relação com a tradução.
4. **Fontes e glyphs**: verificar se os caracteres usados pela tradução existem nas fontes convertidas e se os glyphs da própria ISO são preservados. Recuperar o glyph original quando necessário; não desenhar substitutos por conveniência.
5. **Imagens/texturas e outros recursos visuais**: inventariar as alterações da ISO traduzida e comparar com os twins/render pack e recursos que o Zohar realmente carrega. Os quatro arquivos de imagem auditados anteriormente são apenas uma amostra, não cobertura completa.
6. **Recursos textuais fora das tabelas já modeladas**: procurar conteúdo de jogador que exista em arquivos binários/raw ainda não representados pelo Zohar. Só adicionar suporte quando a presença e o papel visível do recurso forem demonstrados.

A validação final deve comparar, por recurso, a tradução já presente na ISO com o que o jogo recompilado realmente mostra. Classificar cada item como: preservado automaticamente, integrado via mod/bridge, ainda não suportado pelo port, ou não traduzido na ISO. A meta de conclusão é que não reste conteúdo PT-BR da ISO sem uma dessas classificações e que todo conteúdo já traduzido e suportado apareça no runtime.

#### ISO local de referência do usuário — não perguntar novamente

- Caminho informado pelo usuário para a ISO americana de Xenosaga Episode I:
  `C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso`
- Reutilizar exatamente esse caminho em comandos PowerShell que precisem ler a ISO, entre aspas ou como uma string atribuída a uma variável. O caminho deve ser usado automaticamente nas próximas sessões; não pedir ao usuário para informá-lo novamente.
- A ISO permanece na máquina do usuário. Nunca solicitar upload, copiar para o repositório, anexar em relatórios ou incluir em commits/releases.
- Para verificações locais, confirmar apenas que o caminho existe com `Test-Path -LiteralPath $iso`. Se o arquivo não existir mais nesse local, perguntar somente pelo novo caminho.
- Extractor previsto: [JessiGodsibb/Xenosaga1PythonExtractor](https://github.com/JessiGodsibb/Xenosaga1PythonExtractor), que fornece `txfam_ovl.py`, `txcodec.py` e os módulos auxiliares. O comando `txfam_ovl.py dump --iso ... --out ...` continua disponível na versão consultada e gera as linhas consumidas pelo bridge. O extractor também ganhou `cli.py region --iso ...` para inspecionar o executável de boot, SHA-256, tabela de símbolos e inventário de overlays. Esse diagnóstico deve ser executado primeiro, pois o caminho salvo pode apontar para uma imagem modificada; o rótulo USA retail não prova que os overlays sejam idênticos ao disco retail. Os relatórios `rows.json` e `*-map.json` contêm strings extraídas da ISO e devem permanecer locais; pedir ao usuário somente contagens/status e mensagens de erro necessárias.

O usuário tem acesso a versões brasileiras de Episode I e também testou um patch xdelta PO.B.R.E./TransXeno aplicado sobre uma imagem americana original.

O erro `bar_m.xtx` surgiu nos dois cenários. O trabalho atual está focado em diagnosticar corretamente a camada ARX antes de decidir qualquer regra de compatibilidade.

**Não assumir** que toda ISO traduzida, todo Undub ou todo patch usa exatamente a mesma estrutura. Identificar e registrar qual imagem/patch foi testado, sem redistribuir os arquivos do jogo.

### Episode II — adiado

Episode II está **fora do escopo ativo**. Não realizar novas alterações de tradução, conversão ou compatibilidade específicas do X2 agora. O teste sintético e os ajustes do conversor registrados nas seções históricas foram feitos anteriormente e não significam que precisamos concluir esse episódio nesta fase. Retomar a investigação quando o usuário estiver perto de começar a jogar Episode II.

### Episode III — fora do escopo atual

Já foi identificada uma tradução PT-BR mantida em [dhverso/xenosaga-3-ps2-ptbr](https://github.com/dhverso/xenosaga-3-ps2-ptbr), com um pacote .zpk específico para Project Zohar no histórico de pesquisa deste projeto. Não recriar, portar nem validar essa tradução durante a fase do Episode I. Quando o usuário estiver perto de jogar Episode III, conferir a versão mais recente do mod e só investigar se surgir um problema concreto.

---

## 7. Testes e validação — estado verdadeiro


**A execução manual `50739079008` foi concluída com sucesso em 21/12/2026**, testando o commit `2eb6dce5faf38b7e58b8e07fa4b96de9592721a7` no único job `windows-x86_64`. O configure, a compilação do FFmpeg, o build completo do Zohar, os testes selecionados, o pacote e o upload do artefato terminaram com sucesso.

| Item | Situação |
|---|---|
| Compilação FFmpeg Windows | Aprovada na CI #50739079008 |
| Build completo Windows x86_64 | Aprovado na CI #50739079008 |
| Testes ARX do Episode I (`test_x1_convert`) | Aprovados |
| Teste sintético ARX do Episode II (`test_game_convert`) | Aprovado nessa CI histórica; fora do objetivo ativo do Episode I |
| Testes XTX/texture twin existentes | Não foram selecionados para execução neste run; continuam pendentes de execução |
| `package_archive` | Aprovado (executado pela fixture de `legal_scan_archive`) |
| `legal_scan_archive` | Aprovado |
| Resultado CTest | 4/4 testes passaram; 0 falhas; 14,55 segundos |
| Pacote Windows com manifesto RecompLauncher | Gerado e inspecionado; ZIP íntegro, 91 entradas |
| Arquitetura PE dos executáveis e DLLs principais | Verificada como AMD64 (x86_64) |
| GitHub Release pública | Não publicada; job `release` foi ignorado |
| Execução real no RecompLauncher | Não testada; integração opcional e não bloqueia a conclusão do Episode I |
| Conversão e início da ISO de Episode I | Confirmados pelo usuário em 21/12/2026; conversão/render 100%, jogo inicia e mostra parte da tradução; cobertura ainda incompleta |
| Conversão da tradução de Episode II | Adiada; fora do escopo ativo |
| Instalação/execução do mod PT-BR de Episode III | Fora do escopo atual; existe mod `.zpk` identificado, não faz parte desta etapa |

### Primeira build Windows concluída

- Run: [CI Windows x86_64 — #50739079008](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50739079008)
- Commit efetivamente compilado: `2eb6dce5faf38b7e58b8e07fa4b96de9592721a7`.
- Resultado: job `windows-x86_64` = `success`; job `release` = `skipped`.
- CTest executou `package_archive` (4,46 s), `legal_scan_archive` (9,84 s), `test_x1_convert` (0,07 s) e `test_game_convert` (0,14 s): **100% passaram, 0 falhas, 14,55 s no total**.
- Artefato Actions: `zohar-windows-x86_64`, ID `17412606703`, tamanho do contêiner `32.960.049` bytes, SHA-256 do contêiner `71c91238cdc361bddf76f15c2f11125af05403f89ebc8d8a0038be9b5d4d73fb`, expiração registrada em 21/03/2027.
- ZIP de distribuição interno: `zohar-0.4.1-windows-x86_64.zip`, 33.033.399 bytes; SHA-256 `85c89878a4d9127399e14cca505350b44de05f2789e6d6d4ebcc65b85255448d`.
- Integridade ZIP confirmada; 91 entradas e 82.079.967 bytes descompactados. Inclui `zohar.exe`, `zconv.exe`, `zmod.exe`, as DLLs de FFmpeg e DXC, `recomplauncher.json`, os packs de textos e os documentos de licença.
- Os executáveis `zohar.exe`, `zconv.exe`, `zmod.exe` e as DLLs principais verificadas têm PE Machine `0x8664` (AMD64). O manifesto local do RecompLauncher está presente.
- O ZIP testado foi baixado e inspecionado no ambiente de trabalho; o pacote interno está em `zohar-0.4.1-windows-x86_64.zip`.
- Não foi executado em um PC Windows real nem pelo RecompLauncher do usuário. A conversão de uma ISO PT-BR real também não foi testada nesta etapa.

Registro histórico da CI inicial. O próximo passo descrito aqui foi superado em 21/12/2026 pela conversão completa e inicialização real do Episode I registradas na seção seguinte.

---

## 8. Próxima ordem de trabalho — concluir o Episode I

Esta é a ordem ativa. **Não iniciar tarefas específicas de Episode II ou III.** Não reabrir o escopo da trilogia sem uma decisão explícita do usuário.

### Bloco A — validar o estado real da infraestrutura

1. Conferir a release, a tag e a branch main do upstream, e comparar com work/ptbr-compat.
2. Conferir CI/build/testes do último commit de código; não contar execuções de documentação como validação de código.
3. Preservar os mapeamentos e o adaptador já criados para MAIN, OV01, OV02, OV10, OV11 e OV12.
4. Tratar todos esses mapeamentos como candidatos estruturais até serem comparados com o dump real da ISO local.

### Bloco B — validar o dump e os mapeamentos com a ISO local

1. Reutilizar automaticamente a ISO já registrada na seção 6; não perguntar novamente o caminho.
2. Executar primeiro `python .\\cli.py region --iso $iso` no extractor; enviar a saída textual com build, boot, SHA-256, símbolos e inventário de overlays. Não presumir que o rótulo USA prove que a imagem é retail intacta.
3. Revisar a saída e confirmar que a imagem é apropriada para os mapas estáticos. Só então executar `python .\\txfam_ovl.py dump --iso $iso --out $env:TEMP\\x1-rows.json`; esse comando continua válido na versão atual.
4. Gerar os seis relatórios locais do bridge e revisar contagens de linhas de entrada, correspondidas, mapeadas, não mapeadas, ambíguas e conflitantes.
5. Corrigir incompatibilidades do bridge com evidência do dump real. Não usar associação aproximada nem enviar ao GitHub os dados extraídos.
6. Pedir ao usuário somente a saída textual do `region`, a tabela de contagens e o texto de erros necessário; nunca pedir `rows.json`, relatórios JSON ou a ISO.
### Bloco C — gerar e validar o primeiro mod de textos do Episode I

1. Extrair as tabelas-base com zmod extract usando exatamente a build e o conjunto de dados que serão usados no mod.
2. Executar x1_text_import_adapter.py com o txcodec.py real para as famílias mapeadas.
3. Revisar todas as recusas, linhas ocultas/bloqueadas, warnings de codec, placeholders, bytes e limites de células.
4. Rodar zmod diff e zmod check; corrigir qualquer linha rejeitada antes de empacotar.
5. Gerar um .zpk local de teste e confirmar que só contém overrides pretendidos.

### Bloco D — fechar as lacunas de texto, cenas e tabelas de dados

1. Comparar os textos do disco traduzido com as tabelas de texto equivalentes do port.
2. Cobrir os textos de programa ainda não mapeados, outras overlays e os dados binários de Episode I, priorizando o que o jogo realmente exibe.
3. Cobrir as cenas e scripts sem perder comandos, placeholders, limites de tamanho ou contexto.
4. Manter uma lista de cobertura por sistema/tabela; não declarar 100% com base em nomes de IDs ou contagens heurísticas.

### Bloco E — fontes, glyphs, imagens e texturas

1. Verificar quais glifos PT-BR não existem nas fontes usadas pelo Episode I e preparar patches compatíveis.
2. Identificar as imagens/texturas realmente alteradas pela tradução, sem presumir que toda textura precisa ser substituída.
3. Usar os twins e dumps de runtime do Zohar para localizar recursos gráficos que aparecem apenas em menus, cenas ou combate.
4. Validar cada asset no renderer e preservar o original quando não houver mudança necessária.

### Bloco F — teste final do Episode I e pacote Windows

1. Converter novamente a ISO de referência e verificar main.zpk e render.zpk.
2. Iniciar uma sessão real e verificar diálogos, menus, exploração, combate e todos os sistemas cobertos pelo mod.
3. Verificar glyphs, fontes, imagens/texturas e eventuais warnings de montagem do mod.
4. Executar os testes Windows x86_64 relevantes e revisar regressões em recursos originais do Zohar.
5. Produzir o pacote final Windows e documentar instalação, conversão, instalação do .zpk e atualização.
6. Só preparar a integração local do RecompLauncher se ela for necessária para a forma como o usuário deseja iniciar o jogo; não publicar nem cadastrar no catálogo.

### Fechamento

Atualizar este handoff com evidências reais de conversão, zmod diff, zmod check, testes Windows e sessão de jogo. O projeto só será marcado como concluído quando os critérios da seção 1 estiverem satisfeitos para **Episode I**. Não fazer merge ou publicar release sem aprovação explícita.

---

## 9. Como trabalhar em cada nova conversa

Ao retomar este projeto:

1. Leia primeiro este `PROJECT_HANDOFF.md`.
2. Confira o estado atual do repositório e da branch `work/ptbr-compat`; não confie exclusivamente no texto deste arquivo se o código tiver avançado depois da atualização.
3. Consulte os commits recentes, as diferenças contra `main`, os testes e o estado real do GitHub Actions.
4. Verifique releases, tags e commits do upstream.
5. Continue a partir do ponto registrado como próxima tarefa. Não repita etapas concluídas sem motivo.
6. Trabalhe em blocos coesos e relativamente grandes, mas mantenha testes, revisões e checkpoints adequados.
7. Se encontrar contradição entre este documento e o código/Actions atuais, investigue e corrija o documento antes de prosseguir com suposições.

### Política para manter este documento atualizado

Atualize o `PROJECT_HANDOFF.md` na própria branch `work/ptbr-compat` sempre que:
- um bloco importante for concluído;
- uma funcionalidade for adicionada, alterada ou abandonada;
- um teste for criado, executado, aprovado ou falhar;
- um build ou workflow mudar de estado;
- houver uma nova decisão de arquitetura ou compatibilidade;
- uma nova release upstream for portada;
- a ordem das próximas tarefas mudar.

Não é necessário escrever uma entrada a cada pequena alteração. Faça atualizações consolidadas após etapas importantes, mas nunca deixe o handoff muito atrás do código.

Antes de terminar uma conversa longa, atualize este arquivo com:
- o que foi feito;
- arquivos/áreas alterados;
- commits relevantes;
- o que foi testado de verdade e seus resultados;
- o que ainda não foi testado;
- bloqueios e riscos;
- a próxima tarefa exata.

**Nunca declare um teste aprovado sem ter visto o resultado de sua execução. Nunca declare uma funcionalidade concluída só porque o código foi escrito.**

---

## 10. Prompt pronto para iniciar novos chats

Copie e envie este texto em uma nova conversa:

```text
Continue meu projeto pessoal do Project Zohar para Xenosaga PT-BR no GitHub.

Leia primeiro e por completo o arquivo PROJECT_HANDOFF.md no meu fork mYagoSec/project-zohar-ptbr, na branch work/ptbr-compat:

https://github.com/mYagoSec/project-zohar-ptbr/blob/work/ptbr-compat/PROJECT_HANDOFF.md

Esse documento explica a finalidade do projeto para nós, o escopo ativo exclusivo do Episode I, o histórico técnico, as regras de branch, as decisões já tomadas, o estado dos testes e a ordem de trabalho. Siga-o como documento principal de continuidade.

Antes de alterar o código:
1. Confira o estado atual do fork, da branch work/ptbr-compat, dos commits recentes e das diferenças contra main.
2. Confira o GitHub Actions e os resultados reais dos testes. Não presuma que algo passou se não existir uma execução confirmada.
3. Verifique a release mais recente, as tags e os commits do repositório original OpokXeno/project-zohar. Porte as atualizações relevantes para nossa branch antes de continuar, preservando nosso trabalho.
4. Leia os arquivos técnicos necessários para entender o subsistema que será alterado.

Regras obrigatórias:
- Trabalhe somente no meu fork mYagoSec/project-zohar-ptbr e na branch work/ptbr-compat.
- Não altere o repositório original OpokXeno/project-zohar.
- Não faça merge na main, não publique releases, não faça force-push e não altere a base da branch sem minha aprovação.
- Nosso objetivo ativo é concluir a adaptação PT-BR de Xenosaga Episode I, manter as funcionalidades originais e garantir conversão/execução estável. Episode II fica adiado até eu estar perto de jogá-lo; Episode III fica fora do escopo porque já existe um mod PT-BR para Project Zohar.
- RecompLauncher é somente uma conveniência local se for necessária; não é requisito independente nem publique o projeto no catálogo público.
- Trabalhe em blocos grandes e coesos, mas sem sacrificar testes, estabilidade ou revisão. Não faça mudanças especulativas nem remova verificações só para contornar erros.
- Não inclua nem distribua ISOs ou dados protegidos dos jogos.
- Use o PROJECT_HANDOFF.md como referência, mas confirme o estado real do código e dos testes antes de confiar em qualquer informação histórica.

Durante o desenvolvimento, mantenha o PROJECT_HANDOFF.md atualizado no meu fork. Sempre que concluir uma etapa importante, registre o que foi alterado, o que está concluído ou parcial, commits relevantes, testes realmente executados, resultados do GitHub Actions, problemas conhecidos e a próxima tarefa. Não precisa atualizar a cada pequena mudança, mas nunca deixe o documento muito atrás do código.

Antes de encerrar ou trocar de conversa, atualize o PROJECT_HANDOFF.md com o estado exato do projeto, inclusive o que ainda falta e o que não foi testado.

Continue da próxima tarefa indicada no handoff. Não recomece do zero e não me peça para repetir informações que já estiverem documentadas.
```

---

## 11. Registro de sessão

### 21/12/2026 — primeiro build Windows aprovado e artefato verificado

- A CI manual #50739079008 concluiu com `success` no job `windows-x86_64`. O job secundário `release` ficou `skipped`; nenhuma Release pública foi criada.
- A compilação completa do FFmpeg e do Zohar passou. O CTest executou 4 testes (incluindo `package_archive` pela fixture de `legal_scan_archive`) e todos passaram: `package_archive`, `legal_scan_archive`, `test_x1_convert`, `test_game_convert`.
- Foi gerado o pacote `zohar-0.4.1-windows-x86_64.zip`, baixado e inspecionado. O ZIP passou no teste de integridade e contém 91 entradas; executáveis principais e DLLs verificadas são PE AMD64. O manifesto `recomplauncher.json` também está incluído.
- SHA-256 do ZIP de distribuição: `85c89878a4d9127399e14cca505350b44de05f2789e6d6d4ebcc65b85255448d`. O contêiner externo do GitHub Actions tem outro digest, registrado no bloco 7.
- Os quatro testes passaram em 14,55 s. Os testes específicos de XTX/texture twin não foram selecionados para execução e ainda não devem ser declarados aprovados.
- O pacote não foi executado em uma máquina Windows real; a integração com o RecompLauncher local e o teste de conversão da ISO PT-BR ainda dependem do usuário.
- O workflow foi endurecido para este fork: somente `workflow_dispatch`, somente opção `windows-x86_64`, matriz estática `windows-2022`, sem gatilhos de push/tag, e publicação de Release apenas com `publish=true` e tag informada manualmente.
- Próxima tarefa: disponibilizar ao usuário o ZIP Windows aprovado, pedir o teste com a mesma ISO de Episode I e recolher o diagnóstico detalhado do ARX para `data\\char\\citi\\bar_m.xtx`.

### 21/12/2026 — escopo exclusivo Windows 64 bits e primeira CI iniciada

- O usuário confirmou que o único artefato desejado é para **Windows 64 bits (x86_64)**. Linux e macOS estão fora do escopo; não gastar esforço em builds, testes ou pacotes para essas plataformas.
- Ajustado `.github/workflows/ci.yml` para que o `target` padrão de execuções manuais seja `windows-x86_64`. As demais opções herdadas permanecem no workflow, mas não devem ser selecionadas. Essa alteração ocorreu depois do start do run #50739079008 e vale para execuções futuras; o run atual já havia sido iniciado explicitamente com Windows x86_64.
- O usuário iniciou o workflow manual: [run #50739079008](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50739079008), commit testado `2eb6dce5faf38b7e58b8e07fa4b96de9592721a7`, target `windows-x86_64`, `tag` vazio e `publish=false`.
- Último estado consultado: preparação do Windows, checkout, instalação das ferramentas e MSYS2 concluídos; o passo `Build the movie decoding library (Windows)` estava em execução. Configure, build do Zohar, testes, pacote e upload do artefato ainda não haviam começado.
- O log do job ainda não estava disponível enquanto a etapa estava ativa. Não há resultado de build/testes para declarar como aprovado.
- Próxima tarefa: continuar acompanhando o run #50739079008. Corrigir falhas demonstradas pelos logs e confirmar os três testes selecionados e o artefato Windows.

### 21/12/2026 — conferência de continuidade e revisão pré-CI

- Reconsultada a release do upstream: **0.4.1**, publicada em 20/12/2026 às 23:45:10 UTC. O `main` do upstream permanece em `edad942ec37448c0740d9e282a8aaea24f88583e`; não havia commits mais novos para portar.
- Confirmado que o `main` do fork permanece no mesmo commit upstream. O HEAD de `work/ptbr-compat` é `bb2cb380f97d8356643190a2cd651a4f1f50991e`, com comparação de **45 commits à frente e 0 atrás**.
- Conferidos os arquivos alterados de ARX, conversores X1/X2, testes sintéticos, workflow, pacote e manifesto RecompLauncher. A revisão estática não encontrou motivo comprovado para alterar o código antes do primeiro build.
- Confirmado que `test_x1_convert` e `test_game_convert` estão registrados no CMake. `legal_scan_archive` usa a fixture `release_archive`, cuja preparação é acrescentada automaticamente pelo CTest quando o teste dependente é selecionado.
- **Actions continua sem execuções** para a branch; não houve build, teste ou artefato produzido. O workflow só dispara por tag, por push com condições específicas em `main`, ou por `workflow_dispatch`. A execução Windows precisa ser iniciada pelo botão **Run workflow**, com `target=windows-x86_64`, `tag` vazio e `publish=false`.
- Nenhum arquivo de código foi alterado nesta etapa. Próxima tarefa: executar a CI manual do Windows e corrigir somente falhas demonstradas pelos logs.

### 21/12/2026 — documentação permanente de continuidade

- Criado este `PROJECT_HANDOFF.md` como documento principal de continuidade, com a finalidade do projeto para o usuário, objetivos finais, decisões, regras de branch, histórico técnico, situação dos testes, sequência de trabalho e prompt reutilizável para novos chats.
- O antigo `PROJECT_CONTEXT.md` foi transformado em um redirecionamento para este arquivo, evitando que as notas anteriores e agora desatualizadas sejam tratadas como instruções atuais.

### 21/12/2026 — primeira etapa de diagnóstico e preparação

- Confirmado o baseline upstream 0.4.1 e a base da branch.
- Criados diagnósticos ARX mais detalhados para os conversores dos Episodes I e II.
- Adicionada classificação de falhas ARX e testes sintéticos.
- Adicionado teste de conversão sintética do Episode II para divergência de tamanho ARX.
- Auditados os testes existentes do XTX e texture twins.
- Preparado manifesto de uso local do RecompLauncher e inclusão no pacote.
- Corrigido o workflow manual para build/teste/artefato sem Release pública por padrão.
- **Não houve execução de Actions nem build confirmado nesta sessão.** Próximo passo: disparar o workflow Windows e corrigir qualquer falha real antes de testar a ISO.


### 21/12/2026 — diagnóstico real da primeira ISO Windows e instrumentação do cabeçalho ARX

- O usuário executou o pacote Windows gerado pela CI #50739079008 com `Xenosaga Episode I - Der Wille zur Macht (USA).iso`.
- A ISO foi identificada como Episode I, disco 1, programa `SLUS-20469`, mas como dados não catalogados (`untested`). O executável e os três hashes dos diretórios diferem dos conjuntos SLUS-20469 e Undub v1.0b conhecidos. Isso confirma que a imagem não corresponde byte a byte a essas variantes; não identifica, por si só, qual patch ou alteração foi aplicado.
- A conversão avançou até 14% (6.571 de 9.188 arquivos) e falhou em `data\\char\\citi\\bar_m.xtx` com: `reason=ARX decode failed: invalid header, stored=123708, header_packed=invalid, header_unpacked=invalid, directory_unpacked=131152, expanded=failed`.
- O arquivo tem muito mais que os 136 bytes mínimos de cabeçalho. Portanto, o caso não é explicado por tamanho insuficiente para um cabeçalho ARX: a assinatura `ARX\0` ou o quarto word obrigatório igual a zero não passou na validação. O diretório marcou o arquivo como compactado (flag `0x40`), motivo pelo qual o conversor chamou o ARX.
- O erro ocorre na conversão do main pack, antes da etapa de parsing/twins XTX. Ainda não se deve atribuir o problema ao parser de texturas nem assumir que o arquivo possa ser tratado como não compactado.
- Adicionada instrumentação no conversor X1 para mostrar os primeiros 16 bytes do payload em falhas de arquivo compactado. Adicionado teste sintético que verifica a classificação `invalid header` e a representação hexadecimal do prefixo. **Essas alterações foram escritas, mas ainda precisam de build/CTest Windows e de nova execução pelo usuário; não declarar aprovadas antes desses resultados.**
- Próximo passo: executar a CI manual somente Windows x86_64, disponibilizar o novo pacote e repetir a conversão da mesma ISO. Usar o novo campo `prefix=` para distinguir a assinatura presente e decidir a correção específica sem afrouxar a validação ARX.


### 21/12/2026 — regra de fallback ARX confirmada no leitor original e implementada para Episode I

- A investigação foi ampliada ao código descompilado do próprio Episode I, em `OpokXeno/xsg-i-decomp`, commit `5c0dc1cc877a11e797464171b2ce85fbcf2f174d`. Em `src/main/xgl_cd.c`, a função `extract()` chama `xglArxExtract` somente quando o primeiro word tem a assinatura ARX e o quarto word é zero. Quando essa condição não é satisfeita, ela copia os bytes armazenados sem descompactar, mesmo se o registro do diretório tiver a flag `0x40`. `src/main/xgl_timer0.c` confirma a mesma condição no início do descompactador. Essa é evidência direta do comportamento do jogo, não uma suposição baseada apenas em ferramentas externas.
- A conversão do Episode I agora espelha a condição com a nova função `zgc::arx_header_matches_game`. Se o registro diz packed, mas o payload falha na verificação de assinatura/flags do runtime, o conversor guarda exatamente os bytes armazenados (comprimento `stored_size`) e adiciona uma nota com tamanho, tamanho expandido declarado e os 16 primeiros bytes em hexadecimal.
- Se o payload passa pela verificação de assinatura/flags do jogo, o caminho não foi relaxado: `arx_expand` ainda exige o cabeçalho ARX completo, mantém o limite de 64 MiB, recusa stream truncado/código inválido e exige que o resultado tenha o tamanho declarado no diretório.
- O teste sintético principal agora inclui `data\\char\\citi\\bar_m.xtx`: XTX cru de 16 bytes, marcado como packed e com tamanho expandido antigo de 6.000 bytes. O teste espera preservação byte a byte do conteúdo cru no `main.zpk`, uma nota de fallback e que ele não conte como arquivo expandido. Um segundo caso reduz o tamanho armazenado de um ARX válido para 16 bytes e espera erro de cabeçalho truncado, para garantir que o fallback não esconda ARX incompleto. Os testes ARX de size mismatch e prefixo inválido permanecem.
- Atualizado `docs/x1/conversion.md` e o comentário de `ConvertReport.notes` com a regra confirmada e a distinção entre fallback cru e erro de ARX malformado.
- Commits de código/documentação desta etapa: `a08da001c16ca6986665bcf5ea86b350b34d61e8` (API da regra do runtime), `0a5ce3f92a66cb5809810258833d0d8d5033ada4` (implementação ARX), `b15925ca89a9d056819c15070665244e75461fba` (fallback no conversor X1), `78783e819ff4d5720290eddf86a5fcfbca60f749` (testes), `a978b12a6aa71532cf4991c19f4b12fef3ba266c` (documentação) e `500d59b72d0c4fad6bffbce84d362f4ef9aff389` (comentário do relatório).
- **Validação ainda pendente:** os arquivos foram atualizados na branch, mas nenhum build/teste foi executado depois dessas alterações. A próxima execução manual deve ser somente `windows-x86_64`, com `publish=false`; a etapa de Actions não pode ser declarada aprovada até o log confirmar build e CTest. Depois, repetir a mesma ISO original do teste e observar se o fallback permite continuar além de 14%.
- Próxima tarefa: validar a nova revisão no Windows Actions; se passar, entregar o artefato ao usuário e coletar o resultado da conversão e qualquer falha subsequente no render pack.


### 21/12/2026 — revisão final da regra ARX e verificações de fluxo de log

- Conferido o wrapper `game_convert_disc` em `games/x1/convert/x1_convert.cpp`: todas as `ConvertReport.notes` são enviadas a `zlog_write(zlog_channel("convert"), ZLOG_WARN, ...)`. Portanto, o fallback de um payload não-ARX fica registrado como aviso durante `zconv convert`, não apenas guardado internamente.
- Conferida a camada comum `app/convert/conversion.cpp`: ela verifica os packs escritos antes de construir/aceitar o render pack. O conteúdo cru guardado com o tamanho armazenado é lido e verificado pelo ZPK como qualquer outra entrada.
- Adicionado teste unitário específico para a outra condição da regra original: assinatura `ARX` com quarto word diferente de zero deve falhar em `arx_header_matches_game` e `arx_is_packed`. Commit: `65989f1cf26c27e677e14b51faf88166a954a90d`.
- Ajuste de formatação em `docs/x1/conversion.md`: commit `39067aef1cb12514cb4a269050c2d073b8d2724f`.
- HEAD confirmado na conferência: `347bc79c4fd88dbd9148c3537df6e07257ac8729`; `work/ptbr-compat` estava 68 commits à frente e 0 atrás de `main`, cujo SHA-base segue `edad942ec37448c0740d9e282a8aaea24f88583e`. Não havia run `workflow_dispatch` associado ao HEAD. **Ainda não houve build/CTest após as alterações ARX desta etapa; toda a validação permanece pendente da próxima CI manual Windows x86_64.**


### 21/12/2026 — primeira CI após o fallback ARX e correção do teste de retomada

- A execução manual #50754603290 testou o commit `55067e4c9a46fb9fac52695da38265abee78322c`, na opção `windows-x86_64`. A configuração e a compilação completa do Zohar passaram.
- O CTest executou quatro testes: `package_archive` e `legal_scan_archive` passaram; `test_game_convert` passou; `test_x1_convert` falhou em uma única asserção, após 140 verificações: esperava `report.files_expanded == 2`, mas recebeu 1. Não houve artefato gerado porque o job terminou em falha; o job `release` foi ignorado.
- A falha estava na expectativa do teste de conversão interrompida/retomada, não na compilação nem no fallback ARX. A primeira chamada para depois de dois arquivos, e o segundo deles (`pc01.chr`) já é expandido nessa chamada. Na retomada, o ZPK reconhece os dois arquivos concluídos e os reaproveita; portanto, eles não são expandidos novamente nem entram na contagem da nova chamada. Entre os arquivos restantes, só `v.vds` é ARX e é expandido. O valor 1 na chamada de retomada está correto.
- Corrigido `tests/test_x1_convert.cpp` para verificar `files_expanded == 1` tanto na chamada interrompida quanto na retomada, com comentários explicando as duas fases. O comentário do campo em `x1_convert.h` agora esclarece que a contagem é somente das expansões feitas na chamada atual, excluindo entradas retomadas. Commits: `356c7089b2f8558a696ce0cf0e79e4fbbbf7c181` e `bbd9a4ed32fd3f62de5c5ece53a02d84d428ebf1`.
- HEAD atual desta anotação: `bbd9a4ed32fd3f62de5c5ece53a02d84d428ebf1`. A correção ainda não foi compilada/testada pela CI. Não usar o artefato anterior nem declarar o fallback ARX validado.
- Próxima tarefa: executar novamente o workflow manual apenas para `windows-x86_64`, com tag vazia e `publish=false`. Se todos os testes passarem, inspecionar o pacote e então repetir a conversão da mesma ISO de Episode I.


### 21/12/2026 — CI automatizada para a branch de desenvolvimento

- Para evitar que o usuário precise iniciar manualmente cada validação, o workflow `.github/workflows/ci.yml` agora também dispara em `push` para `work/ptbr-compat`. O gatilho manual `workflow_dispatch` foi preservado.
- A matriz permanece estática e exclusiva para `windows-x86_64` em `windows-2022`. Os passos de Configure, Build, testes sintéticos, criação do arquivo de distribuição e upload do artefato agora executam tanto em `workflow_dispatch` quanto em `push`.
- O job `release` continua restrito a `workflow_dispatch` com `publish=true` e tag preenchida. Um push na branch de desenvolvimento **não publica Release**.
- Pushes que alterem somente `PROJECT_HANDOFF.md`, `PROJECT_CONTEXT.md` ou `docs/**` são ignorados pelo gatilho, para evitar compilações completas por mudanças documentais. Se um mesmo commit também alterar arquivos fora desses caminhos, a CI executa normalmente.
- A alteração de workflow foi commitada em `b1578629e904a1f164f263fab1ffde1208a119b0`; o ajuste para ignorar documentação isolada em `e36e7249655741b32488c2a1c2b38e16c8341c06`.
- A branch contém também a correção da expectativa de `files_expanded` nos commits `356c7089b2f8558a696ce0cf0e79e4fbbbf7c181` e `bbd9a4ed32fd3f62de5c5ece53a02d84d428ebf1`. A correção ainda depende de resultado real do CTest no Windows.
- Próxima tarefa imediata: acompanhar a execução de push criada pela atualização do workflow, confirmar que ela usa o HEAD atual e inspecionar build, testes e artefato. Não pedir ao usuário para clicar em Run workflow enquanto esse gatilho automático estiver ativo.


### 21/12/2026 — auditoria do CI verde sem testes e ampliação da validação X1

- A execução #50756769823 (push, commit `e36e7249655741b32488c2a1c2b38e16c8341c06`) concluiu com sucesso a configuração, o build completo, a criação do arquivo de distribuição e o upload do artefato. Porém, ao ler o log, foi encontrada a linha **`No tests were found!!!`** no passo CTest. A razão era que a configuração ainda definia `ZOHAR_BUILD_TESTS=ON` apenas para `workflow_dispatch`; no gatilho `push`, os testes estavam desligados. O comando CTest retornou sucesso mesmo sem executar nenhum teste. Portanto, o status verde do run #50756769823 comprova a compilação e o empacotamento, mas **não comprova os testes** e não deve ser tratado como validação funcional.
- O artefato da execução foi baixado apenas para inspeção. O contêiner Actions de 32.962.028 bytes passou na integridade e correspondeu ao digest informado pelo GitHub: `cfcfebf0a5916e722eca5c466e016bde0de831bd87ab62051b846fc131fcde43`. Dentro havia o ZIP `zohar-0.4.1-windows-x86_64.zip` de 33.035.264 bytes, SHA-256 `4621ae2e9530560f0bc9670c7fd457f8b816c73322cd1d6e9d5a96b1cb13ee11`, íntegro, com 91 entradas. Os executáveis e DLLs PE inspecionados são AMD64; o pacote inclui `recomplauncher.json`, `zohar.exe`, `zconv.exe`, `zmod.exe`, FFmpeg/DXC e recursos. Esse artefato fica como inspeção técnica e **não é o pacote a usar para validar a ISO**, pois o CTest não executou.
- Corrigido o workflow no commit `be68004ab5b29bf0dad5a590a4b3eedf4fa77f54`: `ZOHAR_BUILD_TESTS=ON` é agora explícito em todos os eventos admitidos no job. A etapa CTest foi reforçada com `--no-tests=error`, para que a ausência de testes passe a falhar a CI em vez de produzir um falso verde.
- A seleção de CTest foi ampliada no commit `6cc33c76d98eaf6ab86c25794f3dc0e6e4cc5151` para incluir `test_x1_gsmem`, `test_x1_texture_twin` e `test_x1_render_pack`, além de `test_x1_convert`, `test_game_convert` e `legal_scan_archive`. O fixture `package_archive` deve ser executado automaticamente como preparação do teste `legal_scan_archive`.
- **Validação pendente:** aguardar a nova CI automática disparada pelo commit `6cc33c76d98eaf6ab86c25794f3dc0e6e4cc5151`. Só declarar a etapa verde depois de ver os testes nomeados efetivamente executando e passando; então inspecionar o novo artefato e retomar a conversão da mesma ISO do Episode I.


### 21/12/2026 — CI #6 aprovada com testes efetivamente executados e artefato Windows verificado

- A execução automática #50762021087, iniciada por `push` na branch `work/ptbr-compat`, validou o commit de código/workflow `6cc33c76d98eaf6ab86c25794f3dc0e6e4cc5151`. Configure e Build passaram; o build completou no Windows x86_64. A etapa CTest foi aprovada e executou sete testes reais, sem testes ignorados ou ausentes: `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert` e `test_game_convert`. Resultado registrado no log: **100% tests passed, 0 tests failed**, em 14,56 s. O fixture `package_archive` foi executado como preparação de `legal_scan_archive`.
- Essa é a primeira validação pós-fallback ARX em que o CTest efetivamente executou os casos; ao contrário do run #50756769823, não há `No tests were found`. O comando agora contém `--no-tests=error`, e o Configure define explicitamente `ZOHAR_BUILD_TESTS=ON`.
- O target `zohar_archive` passou e o artefato `zohar-windows-x86_64` foi enviado com ID `17421917417`, tamanho 32.962.219 bytes e digest SHA-256 informado pelo Actions `b284cdf627d5b586facca71c8386e58746510cd219849e76b39ccea3268dd8d9`. O arquivo de distribuição interno `zohar-0.4.1-windows-x86_64.zip` tem 33.035.261 bytes e SHA-256 `fad5ddf62435929440cd96d93cd303a19b8e52d264807a36ba4b3531984246b2`.
- O contêiner externo e o ZIP interno passaram em `testzip()`; o pacote interno contém 91 entradas. Os 10 arquivos PE encontrados (executáveis e DLLs) têm máquina `0x8664` (AMD64). Confirmados `zohar.exe`, `zconv.exe`, `zmod.exe` e `recomplauncher.json`, cujo nome é `Project Zohar PT-BR (Local)`, repositório `mYagoSec/project-zohar-ptbr`, início por `zohar.exe`. O manifesto foi conferido como JSON válido.
- O job `release` terminou `skipped`: nenhuma GitHub Release pública foi criada. A execução foi exclusivamente Windows x86_64.
- A execução #6 prova build, testes sintéticos selecionados, scanner legal do pacote e integridade/arquitetura do arquivo distribuído. **Ainda não prova conversão da ISO PT-BR do usuário, execução do jogo em Windows real ou integração local no RecompLauncher.** O próximo passo é o usuário extrair esse pacote e repetir a conversão da mesma ISO de Episode I, observando se o fallback mantém `bar_m.xtx` e se o processo avança até verificar main pack e gerar o render pack. Caso apareça uma falha no render, tratá-la como etapa separada do ARX/main pack.


### 21/12/2026 — primeira conversão completa e validação real em jogo da ISO PT-BR (Episode I)

- O usuário repetiu a conversão no pacote Windows x86_64 produzido pela CI #6, usando a ISO `C:\\Users\\Yago\\Desktop\\Demais pastas\\xdelta\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`, no destino padrão `%APPDATA%\\zohar\\data\\x1`.
- A primeira tentativa foi interrompida manualmente pelo usuário em 19% (8.636/9.188 arquivos). Na execução seguinte, o mecanismo de retomada reutilizou 8.891 entradas de uma execução anterior e escreveu 297 arquivos novos. **A interrupção não corrompeu a conversão.**
- Resultado final informado pelo usuário:
  - `convert 100% (9188 of 9188 files)`
  - `verify 100% (9189 of 9189 files)`
  - todas as etapas de renderização concluíram (2/2, 3032/3032, 2530/2530, 2119/2119, 1221/1221, 112/112);
  - `verified: .../x1/main.zpk`
  - `render pack built`
- **O usuário iniciou o jogo pelo `zohar.exe` e confirmou que ele funciona e exibe conteúdo da tradução PT-BR.** Isto é a primeira validação de jogo real do fluxo desta ISO, além dos testes sintéticos da CI.
- O usuário relata cobertura parcial da tradução: diálogos e textos de cutscenes aparecem em português, mas ainda há textos de combate/outras interfaces não traduzidos; algumas imagens/texturas da tradução também não aparecem. Ele também percebeu que uma indicação/prompt de pressionar START para pular uma cutscene, presente no fluxo anterior, não aparece agora. Ainda não há exemplos visuais, logs ou identificação do asset exato; não classificar esses sintomas como uma falha única antes de investigar.
- A ISO continua classificada pelo conversor como `data untested`, diferente dos hashes de catálogo SLUS-20469 e Undub v1.0b. A conversão e a renderização foram concluídas, mas a compatibilidade integral de todos os recursos da tradução ainda não foi demonstrada.
- A documentação existente do projeto já define mecanismos apropriados que devem ser investigados antes de criar outro sistema:
  - Episode I tem tabelas de textos substituíveis por mods, inclusive `battle.csv` (Ether, técnicas, nomes de inimigos e mensagens de batalha) e `menus.csv`, além das tabelas de diálogo/eventos;
  - o modding aceita substituições de imagens individuais em PNG/DDS para texturas de cenário, personagens, objetos, telas 2D, interface de batalha, efeitos e fontes;
  - há exportação/dump de imagens para o formato de mod, e suporte a legendas externas `.cap` junto dos filmes quando fornecidas por um mod;
  - algumas imagens que o jogo decodifica ou cria durante a execução não são twins e não participam do atual mecanismo de substituição/dump; twins sem caminho de origem conhecido também não são substituíveis/dumpáveis. Estas são limitações documentadas que podem explicar parte das lacunas, mas precisam ser correlacionadas a exemplos reais.
- Nova frente aprovada para investigação: transformar a tradução parcial atual em uma camada/mod PT-BR do Zohar, mapear os textos de combate e menus que ainda faltam, identificar texturas/twins não reconhecidas, e recuperar a indicação de pular cutscene quando possível. Preservar a ISO e os dados originais; não enfraquecer parsers ou validações para forçar assets desconhecidos a carregar.
- Nova frente de integração: o usuário descreveu um frontend Steam que é provavelmente o **RetroArch**, por reunir núcleos, filtros CRT/shaders, overlays e RetroAchievements. A pesquisa confirmou que o RetroAchievements já possui conjuntos PS2 para Episode I (game 3155), Episode II (3157) e Episode III (3212). A política atual para recomps/decomps permite integração com os conjuntos existentes em **casual mode apenas**; Hardcore e leaderboards não podem ser usados. A orientação oficial recomenda `rcheevos/rc_client`, identificação por hash RA do disco original e leitura de memória original do console.
- A ISO traduzida atual é considerada `untested` pelo Zohar; isso não prova que o hash RA falhará, mas a identificação do conjunto precisa ser testada. Idealmente manter o hash do disco USA reconhecido e portar as alterações da tradução para um mod separado, em vez de depender do hash de uma ISO modificada.
- Não assumir que o RetroArch possa aplicar seus shaders/overlays ao processo nativo `zohar.exe`: o Zohar não roda como um core Libretro. Para conseguir o visual CRT no Zohar, investigar um pós-processamento/shader nativo no renderer. RetroAchievements é uma integração separada e tecnicamente viável no próprio Zohar por `rcheevos`, sujeita à política acima. A integração já existente com RecompLauncher é somente um manifesto de inicialização, não uma integração de vídeo ou conquistas.
- Próximas prioridades:
  1. coletar exemplos específicos (tela/foto do texto de combate, imagem traduzida ausente, prompt START) e logs do Zohar;
  2. mapear os itens no sistema de text tables, data tables, textura/twin e recursos de filme; preparar um mod PT-BR incremental;
  3. avaliar identificação por hash e memória para `rcheevos` nos três episódios;
  4. desenhar uma camada de shader CRT nativa que não dependa de hospedar o jogo no RetroArch.
- Não afirmar que as lacunas foram corrigidas, que RetroAchievements já funciona no Zohar, ou que qualquer integração foi testada. Esta seção registra os relatos e a pesquisa inicial; não houve alteração de código nesta etapa.


### 21/12/2026 — delimitação do escopo após o primeiro teste jogável

- O usuário esclareceu o objetivo desta nova etapa: **prioridade exclusiva é aumentar a cobertura da tradução PT-BR no Project Zohar**, não adicionar recursos visuais ou integrar o frontend RetroArch.
- O objetivo não é traduzir somente a indicação de START ou corrigir um prompt isolado. Esse exemplo foi apenas uma evidência de que algum conteúdo traduzido não está aparecendo. A meta é que **todo o conteúdo traduzido disponível para o jogo seja reconhecido e exibido**: diálogos, cutscenes, menus, textos de combate, nomes, descrições, fontes/glyphs, imagens, texturas e demais assets que a tradução brasileira altere.
- A investigação deve identificar, por tipo de recurso e por exemplo reproduzível, se o conteúdo:
  1. já existe na ISO modificada e foi preservado pelo conversor;
  2. está presente no pack convertido mas não é lido pelo caminho atual do jogo;
  3. depende das tabelas/mods do Zohar e ainda não foi portado para elas;
  4. usa textura, fonte, imagem, dados de interface ou formato ainda não reconhecido/exportado pelo pipeline atual;
  5. não pode ser alterado atualmente por limitação real do port e exige suporte novo.
- Não presumir que todo texto faltante seja uma única falha. Diferenciar scripts/volumes de diálogo, tabelas do programa e batalha, tabelas de dados, fontes e imagens/texturas. Usar os mecanismos existentes de modding, text/data tables, dump/export de twins e substituição de PNG/DDS antes de criar caminhos alternativos.
- **Não implementar** filtros CRT, shaders visuais, overlays, molduras ou efeitos de pós-processamento como parte deste escopo. **Não modificar, fazer fork ou adaptar RetroArch** para aceitar o executável nativo do Zohar. O usuário explicitamente não quer essas funcionalidades.
- RetroAchievements pode permanecer anotado como possibilidade separada e opcional para o futuro, mas não deve consumir a prioridade de desenvolvimento antes da cobertura da tradução e não deve ser iniciado sem uma decisão posterior do usuário.
- O usuário elogiou a execução e confirmou que o Episode I recompilado está rodando muito bem em seu PC, com parte da tradução PT-BR funcionando; sua experiência anterior no PCSX2 era inviável por desempenho. Preservar como evidência de sucesso do caminho nativo/recompilado. Não confundir o desempenho observado pelo usuário com uma validação geral de todos os PCs ou de toda a trilogia.
- Diretriz de continuidade: todas as mudanças futuras devem melhorar a fidelidade e a completude da tradução PT-BR, preservando estabilidade e compatibilidade com o restante do Zohar.


### 21/12/2026 — estratégia de compatibilidade da tradução sem upload de ISO/patch pelo usuário

- O usuário informou que, por limitações de anexos do ChatGPT Free, **não consegue enviar a ISO nem o arquivo de patch**. Não solicitar esses arquivos nas próximas etapas; a investigação deve partir do código e das fontes públicas e, quando depender de evidências locais, coletar relatórios textuais pequenos produzidos no PC do usuário.
- Fontes públicas localizadas para Episode I:
  - João13, página da tradução PO.B.R.E./TransXeno: versão 2.0.1, lançada em 21/08/2018; orienta aplicar sobre a ISO americana original com serial `SLUS-20469`; informa scripts de caixas de diálogo, keywords, scripts principais de vídeos/cenas legendadas, descrições de itens/equipamentos e acentos em 100%, edição gráfica principal em 100% e secundária em 90%; menciona variantes DUB/UNDUB e mudanças em dados binários (itens, técnicas, armas e habilidades). Página: https://joao13traducoes.com/2018/01/ps2-xenosaga-episode-i-der-wille-zur-macht-pobre-e-transxeno/
  - A página de Jogos Traduzidos também identifica a versão 2.0.1 como patch xdelta para a versão americana e reporta os mesmos índices gerais: https://jogostraduzidos.com/xenosaga-episode-i-der-wille-zur-macht-pt-br-playstation-2/
- Fontes públicas localizadas para Episode II:
  - João13, página PO.B.R.E./TransXeno: versão disponibilizada em 07/10/2018; discos americanos `SLUS-20892` e `SLUS-21133`; declara textos gerais, diálogos, vídeos/cenas e revisão em 100%, fonte principal com acentos 99%, fonte secundária 80% e gráficos 90%. Página: https://joao13traducoes.com/2018/10/ps2-xenosaga-episode-ii-jenseits-von-gut-und-bose-pobre-e-transxeno/
- Esses índices são declarações publicadas pelos responsáveis/repositórios de divulgação da tradução; ainda não constituem inspeção direta do binário xdelta nem validação dentro do Zohar. A investigação futura deve manter essa distinção.
- Estratégia sem arquivos binários enviados ao chat:
  1. continuar lendo e modificando o código do fork, documentos técnicos, fontes de decompilação e ferramentas públicas;
  2. mapear no Zohar cada formato que a tradução altera: volumes/scripts, text tables, data tables, menus, arquivos de fonte/glyphs, XTX/TXY, membros de archives, efeitos, legendas e filmes;
  3. criar testes sintéticos para os parsers/importadores e testes de regressão sobre formatos documentados;
  4. priorizar uma ferramenta/relatório local de diagnóstico (por exemplo, extensão de `zconv`/`zmod`) que rode contra os dados já convertidos na máquina do usuário e emita apenas texto pequeno: tipos e caminhos de recursos encontrados, IDs/chaves ausentes, contagens, arquivos recusados e motivos, hashes de conteúdo e avisos de textura/twin sem caminho. O relatório não deve exportar nem anexar conteúdo protegido do jogo;
  5. solicitar ao usuário somente o resultado textual desse diagnóstico ou algumas linhas de log quando isso for indispensável, nunca a ISO ou o patch inteiro;
  6. quando as fontes públicas permitirem, inspecionar diretamente os artefatos de patch distribuídos publicamente por seus autores, sem redistribuir conteúdo do jogo; se o arquivo não puder ser recuperado ou analisado, registrar a limitação e usar a instrumentação local.
- O Episode I real do usuário já converteu e iniciou com a tradução parcialmente visível. A ISO foi classificada como `untested` por divergência de hashes de catálogo, apesar de o boot serial ser `SLUS-20469`; não presumir que todos os arquivos modificados pelo patch sejam plenamente suportados apenas porque conversão e render pack terminaram.
- Resposta honesta de escopo: é possível avançar bastante sem receber ISO/patch, porque o código, os formatos e a documentação pública fornecem uma base de engenharia ampla. Contudo, não prometer 100% de cobertura antes de mapear os recursos efetivamente alterados e validar os tipos de asset que hoje não aparecem. Caso algum conteúdo só possa ser identificado por diferença entre a mídia original e o patch e não exista referência pública equivalente, usar o diagnóstico textual local como alternativa; não transformar o upload binário em pré-requisito.
- Manter as restrições da entrada anterior: prioridade é cobertura da tradução PT-BR; sem CRT/shaders/overlays e sem modificações no RetroArch. RetroAchievements permanece apenas como ideia futura e opcional, sem trabalho ativo.


### 21/12/2026 — primeira correção da fonte HD e diagnóstico local da tradução PT-BR

- Conferido o upstream OpokXeno/project-zohar: a branch principal estava em 93fcacb9dc84c976522e223a1f2bb8d5d715a753, com quatro commits depois da base da branch pessoal (edad942ec37448c0740d9e282a8aaea24f88583e). A release mais recente consultada continua sendo 0.4.1.
- Portada seletivamente a correção upstream b8a2e73f658c2104c275ecf19a394ee2f0e72724 (X1 HD font shadow ordering sob ZR_BLEND_DEST_ALPHA, upstream issue/PR #132):
  - em janelas de diálogo que usam blend com alpha do destino, desenha primeiro o glifo principal;
  - desenha sombra/contorno depois, um nível de profundidade atrás, sem escrever alpha no framebuffer (ZR_WRITE_RGB e ZR_MASK_KEEP);
  - restaura os estados de profundidade, máscara de cor e escrita de máscara.
  - Adicionado tests/test_x1_font_hd_shadow.c e registro do teste em tests/CMakeLists.txt. O teste cobre blend ZR_BLEND_DEST_ALPHA, blend normal de menu e a fonte original em escala 1x.
- Os commits upstream específicos de Episode II (#129) e Episode III (#130 e #133) não foram trazidos nesta etapa: a prioridade atual continua sendo Episode I e a correção da fonte X1 não exige esses outros changesets.
- Investigação de games/x1/convert/x1_text_forms.cpp: a função merged_table() lê as camadas de text\main.en.txt, text\ov01.en.txt e as demais tabelas; entradas fornecidas pelos packs do jogo podem substituir as tabelas de referência que vêm no x1.project.zpk. text_export() exporta esse conteúdo efetivo para menus.csv, battle.csv etc. Portanto, a extração do zmod pode revelar o texto que a ISO modificada realmente fornece para os menus e a batalha, sem obter o patch xdelta.
- Confirmadas as 17 fontes de arquivos que sustentam as 36 tabelas de dados X1 documentadas: batdat.bin, tabelas de lojas/habilidades/técnicas/ethers, mapas/savepoints, caixas/itens de evento e os arquivos do terminal (.uml, listas, guias e plugins).
- Adicionado tools/translation/x1_ptbr_diagnostic.ps1, compatível com Windows PowerShell 5.1. A ferramenta chama o zmod extract existente para exportar apenas tabelas de texto, tabelas de dados e twins de fontes/telas centrais; não usa --raw, não exporta a ISO nem faz upload de dados. Faz contagens e procura sinais heurísticos de português, verifica a presença dos arquivos de fontes/tabelas e aceita uma pasta de dump de texturas capturadas durante o jogo. Os arquivos exportados são temporários e apagados por padrão. Documentação de uso em docs/x1/translation-diagnostics.md.
- Limites do diagnóstico: os termos/acentos são heurísticos, não um percentual de tradução; as imagens selecionadas não cobrem todo o conjunto gráfico; uma textura ausente do export pode precisar de observação em runtime ou de uma twin ainda não mapeada. O relatório é uma primeira triagem textual, não prova completude nem correção visual.
- A CI automática de Windows x86_64 foi disparada pelo push do commit aa20f696441adbafe0153623adf1c8b98c98d973 (run #50801267642 no momento desta anotação); ainda não declarar build/teste aprovado até verificar o resultado completo do Configure, Build e CTest. A CI compila e testa o código C/C++; ela não executa o script PowerShell no PC do usuário.
- Nenhum build ou teste local de PowerShell foi executado nesta sessão porque o ambiente de trabalho não tem Windows PowerShell 5.1. A primeira execução real do script deve ocorrer no Windows do usuário com zmod.exe do pacote normal do Zohar.
- Próxima sequência: conferir o resultado real da CI; depois executar o relatório no pacote de Episode I já convertido, revisar os CSVs/contagens e então investigar as texturas que aparecem no runtime dump mas não são cobertas pelas twins atualmente reconhecidas. Não solicitar ISO ou patch.


- Follow-up técnico desta mesma etapa (após a criação inicial do diagnóstico):
  - tools/translation/x1_ptbr_diagnostic.ps1 foi revisado para separar contagens/exemplos das 483 tabelas de cenas e das tabelas de texto do programa (menus, batalha, sistema etc.), listar todas as tabelas de dados e mostrar até cinco linhas de cada saída zmod info. O script contém BOM UTF-8 para a leitura correta de acentos pelo Windows PowerShell 5.1 e evita o uso acidental da variável automática $args.
  - .github/workflows/ci.yml foi atualizado para validar o parser PowerShell 5.1 no runner Windows e incluir test_x1_font_hd_shadow na seleção CTest. A execução #50802138180 (commit 49e4e2cbb972d4a17af73bf4486df170416d9fa9) já passou na etapa Check the PowerShell 5.1 diagnostic script; no último estado observado, Configure estava em andamento e Build/CTest ainda não haviam começado. Portanto, o parser passou, mas a correção C++ e o teste de regressão ainda não estão validados pelo CI.
  - A execução #50801878771 foi cancelada por um push posterior depois de completar a checagem do parser PowerShell; não conta como build/teste.
  - Commits relevantes desta continuação: correção de fonte e teste ed81bdfb7f6e0aa5b722b4bdbb98e5d818b3d6b9; script/encoding/robustez 14acaa3efa62f6159df5e50bb3088ebe504754e5, aa20f696441adbafe0153623adf1c8b98c98d973, a860eccaca54302235cdac1dd0027ba8a3987bb4, 49e4e2cbb972d4a17af73bf4486df170416d9fa9; workflow 767c7a5e3497cd32bf2ff90e188afc6aa50f4520; documentação 4f9744e2b5dfb46ba281116ee7ef70280ea7c096.
- Até a aprovação do build e CTest, não distribuir o novo executável como corrigido. O relatório PowerShell pode ser executado com zmod.exe já existente porque usa comandos e formatos já suportados; a etapa de CI verifica a sintaxe do script, mas não analisa os dados reais do usuário.


### 21/12/2026 — diagnóstico local executado pelo usuário e interpretação das tabelas do programa
- O usuário executou com sucesso `tools/translation/x1_ptbr_diagnostic.ps1` usando o `zmod.exe` da distribuição Windows x86_64, sem abrir o jogo e sem enviar ISO/patch/arquivos brutos. Relatório gerado em 2026-12-21 11:40:40.
- Resultados locais observados:
  - Text tables: 491 CSVs / 12.264 linhas; 483 tabelas de cenas / 9.610 linhas, 2.796 com sinais heurísticos de PT-BR; tabelas do programa / 2.654 linhas, zero sinais heurísticos.
  - `menus.csv`: 685 linhas; `battle.csv`: 1.254; `title-and-terminal.csv`: 104; card-game 416; casino 69; agws-game 123; system 1; sound 2. Nenhuma linha dessas tabelas do programa foi classificada pela heurística como PT-BR.
  - Data tables: 36 CSVs / 4.898 registros, 375 com sinais heurísticos de português. Destaques: terminal/pages 248, terminal/guide 59, field/event-items 36, menus/segment-texts 11, e sinais menores em keywords/mails/mail-tree/plugins/item-boxes.
  - Twins selecionadas: 15 PNGs e 4 index.txt; font0.tex 4 imagens, font1.tex 4, endou/cfwin.xtx 6, yajima/title_obj.xtx 1.
  - `zmod info` encontrou font0/font1 em `main.zpk`, com 4 pictures/twins em cada. As tabelas `text/main.en.txt` e `text/ov01.en.txt` foram listadas sem origem `main.zpk`, consistente com as tabelas do pacote de projeto do Zohar.
- **Correção crucial de interpretação:** zero sinais PT-BR em `menus.csv`, `battle.csv` e demais tabelas do programa NÃO prova que o patch PO.B.R.E./TransXeno não tenha traduzido esses textos. O port não executa o ELF original do PS2 para obter os textos da interface. Conforme `docs/x1/text.md`, as strings visíveis dos programas foram movidas para `games/x1/text/*.en.txt`, compiladas em `x1.project.zpk` e carregadas pelo módulo nativo. `text_export()`/ `merged_table()` exporta a tabela montada no VFS do Zohar. Portanto o diagnóstico registrou o inglês-base do próprio port, não necessariamente as strings traduzidas que o patch inseriu no executável original.
- Consequência técnica: a falta de PT-BR em menu/interface/batalha é agora explicada como ausência de uma camada de tradução/mod para as tabelas nativas de texto do Zohar. O próximo problema é encontrar uma maneira segura e local de extrair/mapear os valores PT-BR do executável/arquivos modificados da ISO para os IDs estáveis de `main.en.txt`, `ov01.en.txt` e outras unidades, gerando overrides de mod. Não presumir que seja possível obter todas as strings com uma varredura simples de ASCII: há controle codes, glyph escapes, arrays com tamanho fixo e limites de formato.
- Diálogos das cenas e tabelas de dados são diferentes: os 2.796 sinais em scenes e 375 sinais em data tables vêm de recursos do disco e mostram partes efetivamente localizadas no material convertido.
- Contagens diferem das tabelas de referência documentadas para a versão inglesa: 12.264 vs. 12.268 linhas de text tables; 4.898 vs. 5.081 registros de data tables. A discrepância maior é `field/event-items.csv` (72 local vs. 255 na documentação), que explica os 183 registros de diferença no total de data tables. Registrar para investigação da versão/dados/parser; não concluir ainda que estejam faltando 183 itens.
- GitHub Actions run #50802138180 terminou em `success`: job Windows x86_64 completo, incluindo a checagem PowerShell 5.1, Configure, Build, teste sintético de conversores de disco e criação/validação do arquivo de release. A etapa release separada foi skipped. Isso valida o build/etapas do workflow, mas não é teste do jogo no PC do usuário nem validação visual de todos os recursos.
- Próxima sequência: (1) revisar como extrair texto visível do boot ELF e de eventuais overlays sem enviar arquivos brutos; (2) mapear os IDs do port para os dados traduzidos; (3) criar um mod PT-BR incremental para text tables; (4) investigar a diferença dos registros de event-items; (5) continuar a cobertura de twins/imagens e glyphs. Não solicitar ISO ou patch ao usuário.

### 21/12/2026 — sincronização upstream X2/X3 e ponte local de textos OV01

#### Estado Git confirmado

- Branch trabalhada: `work/ptbr-compat`.
- HEAD desta anotação: `3c89e506d3ef2e63e15aa3bd064fea4dc6e573b4`.
- `main` permanece em `edad942ec37448c0740d9e282a8aaea24f88583e`; comparação mais recente: **98 commits à frente, 0 atrás**. Nenhuma alteração foi feita em `main`.
- Upstream `OpokXeno/project-zohar` foi revisto até `93fcacb9dc84c976522e223a1f2bb8d5d715a753`; a release mais recente verificada continua sendo `0.4.1`. Tags e commits recentes foram consultados antes da sincronização.
- O fork já continha a correção upstream X1 `b8a2e73` para a ordem da sombra da fonte. Foi criado o commit `a0669bbf0fa217d85994b6435e05d6b2939c64ae` para portar seletivamente os ajustes upstream relevantes para X2/X3, sem rebase, sem force-push e sem alterar o repositório original:
  - X2: `base/include/zohar/zr.h`, `base/render/services/zr_frame.cpp`, `games/x2/include/ov01/m_ef_draw.h`, `games/x2/src/ov01/m_ef_create_smp_01.c`, `games/x2/src/ov01/m_ef_thunder25.c`, `games/x2/src/ov01/m_ef_thunder31.c`.
  - X3: `games/x3/include/x3_font.h`, `games/x3/port/x3_font.c`, `games/x3/src/main/seft.c`.
  - Testes compartilhados: `tests/CMakeLists.txt`, `tests/test_x2_mef_draw.c`, `tests/test_x3_sef_frame_line.c`, `tests/test_zr_image_replace.cpp`.
- O commit `e1364f75c6d9b0e4f6da445bc0712213e929f5a0` adicionou `test_zr_image_replace_default` ao filtro CTest do workflow Windows. A execução [#50829583626](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50829583626) terminou em **success**, incluindo Configure, Build, os testes sintéticos selecionados e a criação do arquivo de distribuição. A etapa separada de publicação de release ficou `skipped`; nenhuma GitHub Release pública foi criada.
- Os testes nativos X2/X3 importados do upstream dependem de `ZOHAR_GAME_LINK_TESTS`, que está desativado no runner Windows. Não considerar esses dois executáveis de teste como validados pela CI Windows; os respectivos fontes e registros de teste foram portados, mas precisam de runner/configuração com essa linkagem para execução real.

#### Descoberta de extração e correspondência

- O executável original `SLUS_204.69` e os overlays ficam na raiz da ISO, fora dos grupos usados para montar `main.zpk`. O Zohar usa esses dados para identificar a edição, mas não executa o ELF original: menus e batalha no port vêm das tabelas próprias do projeto, como `games/x1/text/main.en.txt`, `ov01.en.txt`, `ov02.en.txt`, `ov10.en.txt`, `ov11.en.txt`, `ov12.en.txt` e `ssd.en.txt`.
- Foi estudado o formato de dump de strings do projeto público [JessiGodsibb/Xenosaga1PythonExtractor](https://github.com/JessiGodsibb/Xenosaga1PythonExtractor), versão `v1.4.0`. O extractor é executado localmente pelo dono da mídia; nenhum código-fonte, texto extraído, ISO, patch ou asset desse projeto externo foi copiado para este fork. O novo utilitário do Zohar apenas consome o JSON local produzido pelo comando documentado pelo extractor:
  `python txfam_ovl.py dump --iso SUA_ISO_LOCAL.iso --out rows.json`.
- O mapa público de linhas contém informações úteis para vincular strings a seus donos e campos: `id`, `grp`, `ord`, `ctx`, `src`, além de marcações de oculto/bloqueado. O índice de registro pode ser recuperado de `ord` usando o stride de `0x100000`, e o contexto identifica campos como `name`, `description` e `initial`.
- No código do fork, `games/x1/src/ov01/data_eth_name_get.c` mantém dez arrays estruturados `EthName`:
  - `ethNameTbl[79]`, `itmNameTbl[72]`, `sklNameTbl[67]`, `accNameTbl[180]`, `wepNameTbl[114]`, `bltNameTbl[178]`, `nrmNameTbl[44]`, `spcNameTbl[53]`, `engNameTbl[40]` e `frmNameTbl[40]`.
  - Cada registro representa `name`, `description` e `initial`; quando o campo é um `X1_TEXT_CELL(X1_TEXT_OV01_...)`, o identificador corresponde à chave de `games/x1/text/ov01.en.txt`.
  - A auditoria estática encontrou 2.460 referências `X1_TEXT_CELL`, 1.231 identificadores únicos nesses arrays e 1.254 chaves na tabela `ov01.en.txt`; todas as chaves referenciadas pelos dez arrays existem na tabela atual. Há campos que usam a constante japonesa externa `x1_ethNameJpText`, sem chave PT/EN individual para mapear por este método.
- Isso demonstra uma rota de mapeamento determinística para nomes e descrições de habilidades, ethers, itens, acessórios, armas, munições, partes de AGWS e técnicas especiais. Ainda não demonstra que a ISO local contém a versão PT dessas strings nem que elas já podem ser importadas diretamente.

#### Implementação adicionada ao fork

- `tools/translation/x1_ovl_table_bridge.py`: ferramenta local, somente de relatório, que lê o JSON do extractor e relaciona strings do `OV01` aos IDs de `ov01.en.txt` por tabela, índice e campo estruturado. Aceita `--rows-json`, `--out`, e opções para apontar fontes/tabela alternativas.
- `tools/translation/test_x1_ovl_table_bridge.py`: testes sintéticos para as dez tabelas, existência das chaves, mapeamento dos três campos, campos ambíguos, ponteiros compartilhados entre tabelas, conflitos de texto, linhas de outros overlays e índices inválidos.
- A ponte recusa associações quando grupo e contexto discordam, quando o contexto indica outra tabela proprietária (ou lista de donos truncada), quando mais de um campo aponta para IDs diferentes, quando há conflito de texto para uma mesma chave, quando o índice sai do array ou quando a chave não existe na tabela. Marcações de oculto/bloqueado continuam no relatório; não são promovidas silenciosamente.
- O relatório gerado contém os textos de entrada e deve permanecer local. Não adicionar `rows.json`, relatórios, arquivos de ISO, patch, dumps ou assets ao Git. O utilitário não abre nem altera a ISO e não cria um mod automaticamente.
- `.github/workflows/ci.yml` agora prepara Python 3.11 e executa `python tools/translation/test_x1_ovl_table_bridge.py`. Commits da ponte e endurecimento:
  - `fb86c9c` — primeira implementação.
  - `ebc2767` — correção da enumeração de chaves dos testes.
  - `2af8554` — validação de concordância entre proprietário e contexto.
  - `4322213` — rejeição de donos/campos compartilhados ambíguos.
  - `3c89e50` — teste de ponteiro compartilhado entre tabelas.
- No momento desta anotação, a execução [#50833258424](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50833258424), no HEAD `3c89e506d3ef2e63e15aa3bd064fea4dc6e573b4`, está em andamento. Já estão confirmados como **success** os passos `Test X1 overlay-to-table mapping`, `Check the PowerShell 5.1 diagnostic script` e `Configure`; o passo `Build` ainda está em andamento. Não classificar a execução inteira como aprovada até consultar seu resultado final. As execuções dos commits intermediários foram canceladas por pushes posteriores e não contam como validação.

#### Limites e problemas conhecidos

- A ponte atual cobre somente os dez arrays `EthName` do `OV01`. Ainda não mapeia as strings do ELF `SLUS_204.69` (menus e HUD principal), `enemyNameTbl`, outras tabelas/ponteiros de batalha, títulos da fonte ASCII, strings de outros overlays ou demais famílias.
- O formato de texto legível do extractor não deve ser copiado cegamente para o formato legível do Zohar. As fontes de campo, batalha e ASCII têm regras diferentes; o extractor pode usar escapes de glifos próprios e o Zohar tem seu próprio `zgc::decode_game_text` / `encode_game_text`. Ainda é necessário um adaptador testado para controles, glyphs, acentos, placeholders e limites de bytes.
- O `text_import()` existente no Zohar é o destino preferencial depois da conversão: ele valida IDs, codificação/glyphs, placeholders como `%d`/`%s` e o tamanho de células fixas antes de produzir overrides. A ferramenta atual não chama essa API e não gera mod.
- Não foi lida a ISO/patch do usuário nesta sessão; não foi produzido um dump real de strings PT-BR, nem validada uma substituição de texto em jogo. Não foi solicitado nem recebido qualquer binário protegido.
- O resultado estático de 1.231 IDs confirma cobertura de chaves na fonte C, não cobertura completa da localização nem dos arquivos modificados pelo patch. Não inferir que todos os itens ou textos estejam traduzidos.
- A diferença anterior de `field/event-items.csv` (72 registros no diagnóstico local contra 255 na documentação de referência) continua sem explicação conclusiva e permanece pendente separadamente.

#### Próxima ordem de trabalho

1. Confirmar o resultado final da execução #50833258424 e registrar se Build, CTest e empacotamento passaram.
2. Expandir o mapeamento para o ELF `SLUS_204.69` e `main.en.txt` (menus, textos de sistema e HUD), depois `enemyNameTbl` e demais ponteiros/tabelas de batalha do `OV01`. Continuar recusando associações não comprovadas.
3. Comparar com atenção as categorias de fonte do extractor (field/battle/ASCII) e implementar conversão para a representação legível de `zgc::encode_game_text`, com casos de teste para controle codes, glyph escapes, acentos, placeholders e bytes máximos. Não importar strings cuja fonte/codificação não esteja identificada.
4. Gerar overrides PT-BR por meio do mecanismo nativo `text_import`/ZMOD, inicialmente só para as linhas mapeadas sem ambiguidade; preservar validações e produzir um relatório local de recusas.
5. Só então validar a camada PT-BR com os dados locais do usuário. Se for necessário um dump, ele será gerado no PC do usuário e não haverá pedido de upload de ISO/patch; solicitar apenas um resumo textual pequeno quando indispensável.
6. Depois de consolidar Episode I, investigar formatos equivalentes dos Episodes II e III. Manter a compatibilidade das correções upstream já portadas.

- Permanecem em vigor todas as restrições do projeto: somente `mYagoSec/project-zohar-ptbr` / `work/ptbr-compat`; não alterar `main` ou `OpokXeno/project-zohar`; não fazer merge, force-push, rebase, release ou mudança de base sem aprovação; não incluir ISOs, patches ou dados protegidos; integração RecompLauncher estritamente local; prioridade exclusiva à cobertura PT-BR, sem desenvolver CRT, shaders, overlays visuais ou integração RetroArch.

#### Investigação complementar do mapeamento do ELF principal

- Foi revisado `tools/port/text_pass.py`: objetos nomeados em C costumam gerar chaves por conversão de camelCase para snake_case; literais locais de funções e entradas de tabelas seguem regras diferentes (prefixo do arquivo/tabela + palavras do texto), portanto não é correto supor que todo símbolo do ELF gere diretamente uma chave.
- Teste exploratório entre `config/symbols/main.txt` do decomp público e as 685 chaves de `games/x1/text/main.en.txt`: a normalização simples de nomes de símbolos encontrou somente 5 correspondências diretas. Esse resultado é insuficiente para mapear os menus/strings do ELF e não deve ser usado como estratégia geral.
- Próxima investigação para o ELF principal: cruzar os símbolos/arrays e referências do decompilador com as declarações e células geradas pelo `text_pass.py`, identificando o caso de cada família (objeto nomeado, literal local, array/tabela, tag ASCII ou chamada de fonte de batalha). Só usar associação quando houver referência estrutural verificável; não recorrer a uma correspondência por nome ou texto inglês aproximado como substituto.
- O módulo `txcodec.py` do extractor confirma que fonte de campo, battle grid e fonte ASCII têm regras diferentes; o campo/battle também usam escapes proporcionais próprios. Continuar tratando a conversão para `zgc::encode_game_text` como uma etapa independente, que exige testes de round-trip/controle/glyphs/placeholders antes de alimentar `text_import()`.


### 21/12/2026 — mapeamento por endereço do ELF e expansão dos arrays MAIN

#### Estado e validação
- Branch exclusiva: `work/ptbr-compat`; HEAD de código desta etapa: `303c08ec67959f6fff609aa5d7156a9fb46275ef`. Comparação com `main`: 109 commits à frente / 0 atrás; `main` permaneceu inalterada.
- A execução GitHub Actions [#50844205416](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50844205416), para o commit acima, terminou em **success**: teste Python do bridge, verificação PowerShell 5.1, Configure, Build, testes sintéticos de conversores de disco e criação/validação do arquivo de distribuição passaram. O job separado `release` foi `skipped`; nenhuma GitHub Release pública foi publicada.
- A execução anterior [#50842270909](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50842270909) também terminou em success integral, incluindo Build e testes sintéticos. Uma execução intermediária (#50842057282) falhou somente porque uma chave de contagem do relatório foi renomeada; a chave anterior `ignored_non_table_rows` foi restaurada e a execução seguinte passou. Não usar o run falho como validação.

#### Mapa MAIN por endereço do ELF
- Fonte de metadados: `OpokXeno/xsg-i-decomp/config/symbols/main.renames.json`, commit consultado `5c0dc1cc877a11e797464171b2ce85fbcf2f174d`. O arquivo contém nomes recuperados para placeholders de dados `D_<endereço>` do executável MAIN.
- Foi aplicada a mesma transformação camelCase → snake_case usada pelo gerador de chaves do Zohar. Só foram mantidos os pares em que o nome recuperado normalizado corresponde exatamente a uma chave existente em `games/x1/text/main.en.txt`; não há fuzzy matching nem comparação por texto inglês.
- Adicionado `tools/translation/x1_main_elf_text_addresses.json`, com **547 endereços** e **545 chaves distintas**. Duas chaves aparecem em dois endereços de origem: `menu_shop_quit_text` e `menu_shop_period_text`. Esses casos são preservados e o relatório marca conflito se as duas fontes chegarem com textos diferentes; não seleciona uma silenciosamente.
- O mapa contém endereços e IDs de tabela, não textos do jogo, dumps ou dados da ISO. Ele ainda não é uma prova de que o patch local modificou todos esses endereços, nem é um mod importável por si só.
- O bridge ganhou suporte para validar endereços de linhas `SLUS_204.69` contra esse mapa. Quando há também associação por array/índice, os dois métodos precisam concordar; divergência vira ambiguidade. Endereços sem dono reconhecido podem usar a chave somente quando a correspondência recuperada é exata e a chave existe na tabela selecionada.

#### Expansão estrutural do MAIN
- O leitor de arrays agora cobre seis fontes do port: `e_battle_win_open.c`, `menu_tec.c`, `menu_para_pt_rate_get.c`, `menu_skill.c`, `menu_ether.c` e `menu_1.c`.
- Foram encontrados **33 arrays** com células `X1_TEXT_CELL`, incluindo arrays com tamanho declarado por macro, arrays sem tamanho explícito e ponteiros `char *` mutáveis. O parser só aceita um dono quando sua inicialização pode ser lida e a contagem/ordem é consistente; donos repetidos entre arquivos são recusados.
- As 33 estruturas contêm **104 chaves distintas**. Destas, **96** já estão no mapa recuperado por endereço; outras **8** aparecem apenas nos arrays: duas chaves de velocidade do menu Tech e seis opções do menu Ether. O teste confere esses oito casos por posição.
- Os slots sem `X1_TEXT_CELL` continuam sem chave. Exemplo coberto: o primeiro elemento de `msg01_2_0036DC20` é um ponteiro para objeto externo (`x1_etherYesNoText`) e não é promovido a texto mapeado por este método.
- Considerando a união dos métodos estruturais e de endereço, o mapeamento atual cobre 553 chaves distintas das 685 em `main.en.txt`; **132 permanecem sem associação por estas duas técnicas**. Isso é apenas uma lacuna deste mapa, não prova de que esses textos não existam no ELF ou em outras estruturas. A próxima análise deve priorizar `menu_tec.c` e `menu_para_pt_rate_get.c`, além de tags ASCII e arrays/structs não cobertos por ponteiros simples.

#### Arquivos e próximos passos
- `tools/translation/x1_ovl_table_bridge.py`: modos `--family ov01` e `--family main`; no MAIN, o conjunto padrão de seis fontes pode ser sobrescrito repetindo `--source-main-c`. O relatório permanece local e inclui método de associação, oculto/bloqueado, conflitos e linhas sem mapeamento.
- `tools/translation/test_x1_ovl_table_bridge.py`: agora contém 20 testes, incluindo mapa de endereços, nomes de condições, correspondência endereço/índice, chaves duplicadas, 33 arrays e slots sem `X1_TEXT_CELL`.
- Comandos locais quando o usuário tiver seu dump `rows.json` do extractor: executar a ferramenta com `--family main` para o boot ELF, e com `--family ov01` para o overlay. O JSON de relatório pode conter textos extraídos da mídia; manter fora do Git e compartilhar apenas contagens/IDs e motivos, se necessário.
- Não foram usados ISO, patch ou dumps reais nesta sessão. Os testes de CI usam linhas sintéticas e fontes de código do fork; nenhum relatório real PT-BR foi produzido e nenhuma substituição foi testada no jogo.
- Próxima sequência: (1) inspecionar o restante dos arquivos `games/x1/src/main` por `X1_TEXT_CELL`, arrays/structs, arrays de caracteres e chamadas de tags/fontes; (2) fechar as chaves ainda sem correspondência estrutural; (3) depois implementar um adaptador de codificação field/battle/ASCII para `zgc::encode_game_text`, com round-trip de controles, glyphs, acentos, placeholders e limites; (4) só então produzir overrides via `text_import`.


### 21/12/2026 — validação da ponte MAIN e separação dos textos do port

#### CI e estado Git consolidados
- O commit de código `57c821d83222cb5e68fba4789de94114d09c7cef` foi validado pela GitHub Actions [#50868560654](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50868560654), com conclusão **success** em 21/12/2026:
  - `Test X1 overlay-to-table mapping`: success (24 testes Python).
  - `Check the PowerShell 5.1 diagnostic script`: success.
  - `Configure`, `Build`, `Test synthetic disc converters`, `Release archive` e `Keep the release archive`: success.
- `Release archive` e `Keep the release archive` são etapas do pipeline de CI para construir/guardar o artefato de teste; nenhuma GitHub Release pública foi criada.
- Branch `work/ptbr-compat`: 113 commits à frente de `main`, 0 atrás, no momento desta revisão. `main` e o upstream não foram alterados.

#### Estado atual do mapeamento
- O bridge `tools/translation/x1_ovl_table_bridge.py` agora lê 14 fontes C do MAIN e combina:
  1. ponteiros de arrays estáticos (incluindo arrays sem tamanho explícito e `char *` mutável);
  2. registros simples de `X1_TEXT_ARRAY_CELL(identifier, key)`;
  3. registros simples de `X1_TEXT_POINTER_CELL(identifier[index], key)`;
  4. o mapa recuperado de endereços do ELF MAIN em `x1_main_elf_text_addresses.json`.
- Foram identificados **66 arrays de ponteiros** com células de texto nas 14 fontes. O parser recusa donos repetidos com conteúdo conflitante e não infere posições omitidas de arrays com tamanho simbólico quando a inicialização só informa um prefixo.
- O parser de registros de células aceita somente argumentos simples: identificador, ou identificador com índice numérico de uma dimensão. Membros aninhados como `objeto.campo[índice]` e matrizes multidimensionais continuam deliberadamente sem associação automática, até ser demonstrado o endereço/stride do dono no executável.
- A cobertura por endereço continua sendo 547 endereços / 545 chaves distintas. A união dos IDs recuperados por endereço com as referências `X1_TEXT_MAIN_*` encontradas nas fontes C examinadas cobre 678 das 685 entradas de `main.en.txt`. As 18 chaves adicionais identificadas por ponteiro/registro, fora do mapa de endereço, são:
  - `menu_tec_speed_limited_value`, `menu_tec_speed_unlimited_value`;
  - `menu_ether_msg_0_0036_dc00_ether`, `menu_ether_msg_0_0036_dc00_use`, `menu_ether_msg_0_0036_dc00_set`, `menu_ether_msg_0_0036_dc00_use_e_pts`, `menu_ether_msg_0_0036_dc00_evolve`, `menu_ether_msg_0_0036_dc00_transfer`;
  - `menu_shop_quit_text_2`, `menu_item_msg00_1_0036_d698`, `menu_1_msg_12`;
  - `game_disk_change_mes00_1`, `game_disk_change_mes01_2`, `game_disk_change_mes02_3`;
  - `game_pause_disp_pause_0`, `game_pause_disp_msg1_1`, `game_pause_disp_msg2_2`.
- A interseção/união dos métodos deve ser lida como cobertura de identificadores e candidatos de correspondência, não como prova de que 678 rows reais do extractor foram mapeadas. Alguns IDs são registrados em arrays/structs do port, e os caminhos de membro aninhados acima ainda não entram no relatório.
- Os sete IDs que completam as 685 entradas não pertencem ao ELF retail. Foram confirmados em `games/x1/port/x1_autosave.c`, por chamadas a `x1_text(X1_TEXT_MAIN_AUTOSAVE_...)`: `autosave_slot_label`, `autosave_slot_empty`, `autosave_slot_locked`, `autosave_age_now`, `autosave_age_minutes`, `autosave_age_hours` e `autosave_age_days`. Eles alimentam a interface da função de autosave acrescentada pelo port. Não devem ser procurados ou associados a endereços de texto do executável original.
- A suíte atual tem 24 testes Python para as regras do bridge, incluindo tamanho/ordem de arrays, 18 chaves adicionais, mapeamento de endereço + índice, chaves repetidas, placeholders sem célula e células de salvamento/pausa/troca de disco/Menu 1.

#### Próxima fronteira: fonte correta durante exportação/importação
- `ZGameTextRow` em `base/include/zohar/zgame.h` contém `file`, `id`, `context`, `text` e `source`, mas não um campo de fonte/tipo de face. O CSV de mod usa quatro colunas (`id,context,original,text`).
- `games/x1/convert/x1_text_forms.cpp` chama atualmente uma única `font()` tanto para `text_export` como para `text_import`. Essa configuração é a fonte proporcional de campo, com seus controles e escapes de glyph; ela não expressa por si só as três gramáticas do extractor.
- O extractor separa:
  - `field`: codificação de campo e faces `font0`/`font1` (as faces diferem em alguns glyphs; a face de cenas depende do recurso/cena);
  - `battle`: impressora própria da batalha, com grade 10×18 e escapes `#XX`;
  - `ascii`: fonte estreita de tags, com controles próprios (`0x01` sem operando e `0x03` com um byte de avanço), sem acentos.
- A implementação comum `zgc::GameTextFont` suporta controles, EUC-JP e uma tabela de escapes de glyphs, mas o import/export de X1 ainda passa apenas a fonte de campo. Não presumir que um texto exportado como `battle` ou `ascii` seja fielmente reencodado pela fonte de campo.
- Hipótese a validar antes de implementar: um adaptador local poderia usar o `txcodec.py` do extractor (font/face corretos) para transformar cada texto traduzido nos bytes finais e serializar esses bytes como tags hexadecimais `{XX YY ...}` no CSV do mod. O `zgc::encode_game_text` copia os bytes dentro dessas tags e o `text_import` existente ainda executaria validação de placeholders/conversões e tamanho de célula. Isso é apenas uma proposta: ainda não foi implementada nem testada de ponta a ponta.
- Alternativa mais invasiva: adicionar metadados de fonte/face ao contrato das linhas ou resolver a fonte por tabela/ID no módulo X1. Isso exigiria manter coerência no export, parser CSV, import, docs e consumidores da API; não fazer a alteração antes de decidir como a informação chega de forma estável a cada linha.
- Testes necessários antes de aceitar qualquer solução: round-trip de bytes para `field/font0`, `field/font1`, `battle` e `ascii`; acentos/glyphs e substituições; controles específicos de cada fonte; `%d/%s` preservados na mesma ordem; tags e delimitadores; limites das células; e recusa explícita de caracteres não desenháveis. Nenhum ISO/patch real ou tradução PT-BR foi importado nesta sessão.


### 21/12/2026 — adaptador font-aware validado pela CI

- Código do adaptador: commit `d0c04c960210e287fa0d4d13d51f740988de056e`; correção da validação central do schema: `c663b48d132503fd22f1c0b0cc5dd58afb920963`.
- A GitHub Actions [#50872197779](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50872197779) terminou com **success**. Etapas concluídas com sucesso: 24 testes do bridge, 12 testes do adaptador, sintaxe PowerShell 5.1, Configure, Build Windows, testes sintéticos de conversores, arquivo Windows e upload do artefato. O job público `release` não foi acionado; nenhuma GitHub Release foi publicada.
- `tools/translation/x1_text_import_adapter.py` lê o JSON local do bridge, preserva as colunas `id/context/original` do CSV-base de `zmod extract`, usa o `txcodec.py` instalado pelo usuário com perfil `field`, `battle` ou `ascii`, e coloca os bytes gerados em tags hexadecimais no campo `text`. `text_import` do Zohar copia esses bytes a partir das tags e mantém suas validações de IDs, placeholders e tamanhos.
- O adaptador recusa fontes desconhecidas, chaves ausentes no CSV-base, linhas vazias, bytes NUL, warnings de fallback/perda e linhas marcadas `hide/lock`, salvo opt-in explícito. Relatórios de recusas e warnings são locais.
- Limites ainda não fechados: (1) os testes usam codec simulado e não substituem uma execução local com o `txcodec.py` real; (2) os perfis `font0/font1` são escolhidos por parâmetro, ainda não por linha/cena automaticamente; (3) a validação final com `zmod diff`/`zmod check` e uma sessão de jogo não foi feita, pois não houve ISO/patch/dump real disponível nesta sessão; (4) o relatório JSON deve ficar fora da pasta `text/` entregue ao `zmod`, e o usuário deve preservar a árvore-base extraída intacta.
- Não tratar a CI como prova de tradução PT-BR completa nem de teste em jogo. Ela valida build Windows, testes sintéticos e os contratos auxiliares.
- Estado Git na consolidação: HEAD `c663b48d132503fd22f1c0b0cc5dd58afb920963`; `work/ptbr-compat` = 116 commits à frente / 0 atrás de `main`. `main` e o upstream seguem inalterados.
- Próximo bloco de trabalho: endurecer o adaptador para gravar o relatório mesmo quando nenhuma linha é codificável, deixar padrão de saída explicitamente fora de `text/`, adicionar teste C++ explícito para tags hexadecimais com múltiplos bytes, então executar o fluxo com um dump e CSV-base reais antes de ampliar para as estruturas de menu/structs restantes.

### 21/12/2026 — endurecimento do adaptador X1 e regressão de tags multibyte

#### Implementação concluída
- O mapeamento de destino foi conferido no código de exportação/importação do X1 e na documentação: família `main` → `text/menus.csv`; família `ov01` → `text/battle.csv`. O adaptador mantém apenas essas duas famílias nesta etapa.
- O fluxo de tabelas de programa agora fixa a face `font1`. A face `font0` fica reservada para diálogos/eventos de cena e é recusada pelo adaptador MAIN/OV01. A conversão continua usando `ctl="c0"`, correspondente ao modo usado pelo dump do extractor.
- O adaptador valida que o relatório de bridge seja um objeto e que `counts`, quando presente, seja outro objeto. As mensagens de codec agora descrevem genericamente um warning que exige revisão, sem classificar todo warning como perda de caracteres.
- O relatório JSON é gravado antes da decisão de produzir o CSV. Mesmo quando zero linhas são codificáveis, ele é preservado com todas as recusas, o comando termina com código 1 e não cria um novo CSV.
- O caminho padrão do relatório fica fora da árvore gerada do mod. `--report-out` também é validado e recusado quando aponta para dentro da árvore do mod ou coincide com os CSVs de entrada/saída.
- Os testes Python do adaptador passaram a cobrir: face fixa em font1, saída padrão fora da árvore de mod, rejeição de caminho de relatório inseguro, e execução da CLI em que nenhuma linha é codificável mas o relatório ainda precisa ser produzido. A comparação de caminhos usa `os.path.samefile` para suportar aliases 8.3 do Windows.
- `tests/test_text_forms.cpp` agora codifica a tag completa `{0c 80 80 80 50 54}` e confere que os seis bytes resultantes são exatamente `0c 80 80 80 50 54`. O teste foi adicionado à seleção de CTest no workflow Windows.
- `docs/x1/translation-diagnostics.md` documenta o procedimento local: dump do extractor, relatórios MAIN/OV01, CSV-base de `zmod extract`, geração dos dois CSVs e validação posterior com `zmod diff`/ `zmod check`. Também instrui manter dump e relatórios locais, fora do mod e do Git.

#### CI e estado Git
- A GitHub Actions [#50895795975](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50895795975), para o commit de código `4bdceb456057392e15ce77b79a811935db589369`, terminou em **success**.
- Passaram: 24 testes do bridge; 15 testes do adaptador; verificação do script PowerShell 5.1; Configure; Build completo Windows x86_64; CTest dos conversores sintéticos; criação do arquivo Windows e upload do artefato `zohar-windows-x86_64`.
- O CTest executou 9 testes selecionados, com **0 falhas**. `test_text_forms` foi marcado `Skipped` porque os packs de dados convertidos do usuário não estavam presentes. O novo `check_codec()` é chamado no início de `main()`, antes da guarda que retorna o código 77 por falta desses dados; portanto a regressão de tag multibyte foi exercitada, mas o round-trip de todas as tabelas reais continua sem execução.
- `test_zr_image_replace_default` também foi marcado `Skipped`; os outros testes selecionados passaram.
- O job `release` ficou `skipped`: o artefato de CI foi guardado, mas **nenhuma GitHub Release pública foi criada**.
- No momento desta consolidação, `work/ptbr-compat` está **127 commits à frente e 0 atrás** de `main`; a base de `main` continua em `edad942ec37448c0740d9e282a8aaea24f88583e`. `main` do fork e o upstream não foram alterados.

#### Limites que continuam explícitos
- A CI usa relatórios e codecs sintéticos. O adaptador ainda não foi executado com um dump real do disco/patch local do usuário e com o `txcodec.py` real do extractor; `zmod diff`, `zmod check` e a confirmação dentro do jogo continuam pendentes para essa tradução.
- O trabalho cobre agora um caminho técnico de importação para MAIN e OV01, não a tradução completa do Episode I. Outras overlays, textos de cenas, tabelas binárias, fontes/glyphs e imagens/texturas continuam sendo frentes separadas.
- Próximo bloco: ampliar o mapeamento estrutural/verificável das famílias de texto restantes e das tabelas de dados do X1, sem fuzzy matching e sem declarar cobertura real com base apenas em contagens de IDs.



### 21/12/2026 — mapeamento estrutural inicial da galeria OV11

#### Implementação
- Foi adicionada a família ov11 ao bridge de Episode I. O parser lê somente as chamadas explícitas X1_TEXT_POINTER_CELL(x1_ViewerText[record].text[field], X1_TEXT_OV11_...) de games/x1/src/ov11/cajino_get.c.
- O layout foi conferido em games/x1/include/ov11/cajino_get.h: x1_ViewerText[30], cada registro com dois ponteiros de 32 bits. O extractor txfam_ovl.py identifica o owner x1_ViewerText e calcula a ordem dos ponteiros com stride de 4 bytes; o índice linear correto é record * 2 + field. Não foi usado fuzzy matching nem associação por semelhança do texto.
- O parser recusa registro/campo fora do layout e registro duplicado. Os testes verificam que as 60 posições possuem chave, que as chaves existem em ov11.en.txt, e que exemplos iniciais/finais são associados pelo índice real.
- O adaptador agora aceita ov11 e direciona esse relatório para text/casino.csv. O perfil permanece field/font1 com controle c0, igual às demais tabelas de programa.
- docs/x1/translation-diagnostics.md agora documenta os três destinos existentes: MAIN → menus.csv, OV01 → battle.csv, OV11 → casino.csv (somente as 60 legendas mapeadas).

#### Commits e validação
- 3ca98e8a93dedb6124a113607d95646012ac393f — implementação inicial do mapeamento OV11 e suporte no adaptador. A CI #50922438864 falhou em duas expectativas de teste: o índice 58 era KOS-MOS CG, não Shion CG; Shion CG está no índice 56.
- 5e0010169817800ac8ea176d3aae1e3ba6cad2b6 — correção da ordem real dos índices e da documentação. A CI #50922664056 ainda falhou porque a amostra foi ampliada para seis células, mas a asserção de total ainda esperava quatro.
- 4ed1c6c149a733b6a074f5cd6ec462de0e580113 — correção das duas contagens de teste. A GitHub Actions #50922810428 terminou em SUCCESS: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50922810428
- No run aprovado passaram 26 testes do bridge, 16 testes do adaptador, verificação PowerShell 5.1, instalação das dependências Windows, Configure e Build completos, CTest sintético e criação do arquivo Windows. O CTest selecionou 9 testes, com 0 falhas; test_text_forms e test_zr_image_replace_default ficaram Skipped. A regressão de tags hexadecimais multibyte continuou sendo compilada e exercitada pelo caminho de verificação do codec antes da guarda de dados locais, conforme registrado no marco anterior.
- O arquivo zohar-0.4.1-windows-x86_64.zip foi gerado e enviado como artefato zohar-windows-x86_64. O job release ficou skipped; nenhuma Release pública foi criada.
- As duas falhas intermediárias foram exclusivamente expectativas incorretas dos novos testes; a execução final do commit acima passou por todas as etapas do workflow.

#### Estado Git
- HEAD de work/ptbr-compat: 4ed1c6c149a733b6a074f5cd6ec462de0e580113.
- Comparação confirmada contra main: 131 commits à frente, 0 atrás. A base continua edad942ec37448c0740d9e282a8aaea24f88583e.
- main do fork e OpokXeno/project-zohar permanecem inalterados. O porte dos quatro commits upstream posteriores à versão 0.4.1 já estava presente antes deste bloco.

#### Limites e próxima etapa
- As 60 posições são as células de texto registradas no código do port, não uma garantia de que o dump real contenha 60 strings independentes: o extractor agrupa referências ao mesmo endereço e escolhe a menor ordem. A associação por dump real ainda precisa ser conferida com os relatórios locais do disco/patch do usuário.
- Ainda não foi executado o adaptador com txcodec.py real, CSV-base de dados locais, zmod diff/zmod check, nem confirmado em jogo. A CI usou fixtures sintéticas; não prova cobertura PT-BR funcional.
- O restante de casino.csv (9 linhas), os outros overlays, cenas, tabelas binárias, glyphs/fontes e assets gráficos permanecem pendentes.
- Próximo alvo de análise: overlay OV02 e title-and-terminal.csv. Já foram localizados registros simples de ponteiros/arrays em task_umn_top_win.c, title_hdd_install.c, tsk_umn_mail_pas.c, tsk_umn_plugin_pas.c, tsk_umn_simulation_pas.c, tya_uml.c e umn_guno_data_base_get.c. Antes de ativar a família, conferir colisões de nomes de símbolos estáticos entre translation units e separar os membros aninhados de structs, que o parser atual não interpreta. Preservar a recusa de mapeamentos ambíguos.


### 21/12/2026 — mapeamento inicial de ponteiros do overlay OV02

#### Implementação concluída no código
- Foi adicionada a família `ov02` ao bridge X1 e ao adaptador font-aware. O destino correto é `text/title-and-terminal.csv`, correspondente à tabela do overlay de título/terminal documentada em `docs/x1/translations.md`.
- A análise de sete fontes de `games/x1/src/ov02/` encontrou 15 owners estáticos sem colisões de nome entre translation units, totalizando 45 ponteiros:
  - `task_umn_top_win.c`: `moji00_0[4]`, `moji01_1[4]`;
  - `title_hdd_install.c`: `mes_7[3]`;
  - `tsk_umn_mail_pas.c`: `msg00_0_00A10618[5]`, `text_3_00A10650[2]`, `text2_4[4]`;
  - `tsk_umn_plugin_pas.c`: ponteiro escalar `msg00_0_00A10C40`;
  - `tsk_umn_simulation_pas.c`: `ListText[7]` e ponteiro escalar `msg00_0_00A10888`;
  - `tya_uml.c`: ponteiros escalares `idx_7` e `idx_kana`;
  - `umn_guno_data_base_get.c`: `msg00_1_00A10700[3]`, `text_3_00A10720[5]`, `text2_2[3]` e `msg00_0_00A106F8`.
- O parser exige que o conjunto de inicializadores estáticos `X1_TEXT_CELL` coincida exatamente com os registros simples `X1_TEXT_POINTER_CELL`. Ele recusa owners repetidos, inicializadores sem registro, registros sem inicializador ou chaves divergentes.
- `X1_TEXT_ARRAY_CELL` foi deliberadamente excluído: ele monta buffers de caracteres mutáveis, não slots de ponteiro. Membros aninhados de structs (por exemplo as captions compostas do mail) também permanecem fora do mapa até existir uma regra comprovada de owner/stride/offset do ELF. Nenhuma associação por semelhança textual foi usada.
- Foram adicionados testes para os 15 owners/45 chaves, presença das chaves em `ov02.en.txt`, exclusão dos buffers/structs aninhados, mapeamento por owner/índice e destino `title-and-terminal.csv` do adaptador.
- `docs/x1/translation-diagnostics.md` inclui agora o comando de relatório OV02, o CSV-base correto e o limite exato da cobertura.

#### Validação real disponível até esta atualização
- Commit de código: `0122cba134fb1951f8deb10cfa4cb5f972b7c2be` — `tools: map verified OV02 static pointer text cells`.
- A GitHub Actions [#50927582732](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50927582732) está associada a esse commit.
- Já terminaram com **success**: teste do bridge X1 (incluindo os novos casos OV02), teste do adaptador, verificação do script PowerShell 5.1, instalação de dependências Windows e Configure.
- **Build Windows ainda está em andamento** neste registro. CTest dos conversores, geração/retenção do arquivo de CI e conclusão do workflow ainda não possuem resultado final confirmado. Não declarar essa CI verde até consultar sua conclusão real.
- O run anterior [#50922810428](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50922810428), do marco OV11, terminou com success, mas não valida o código OV02 introduzido depois.
- Nenhum dump de ISO/patch local, `txcodec.py` real, CSV-base do usuário, `zmod diff`, `zmod check` ou sessão de jogo foi executado.

#### Limites e próxima etapa
- Os 45 ponteiros são um subconjunto estrutural validado pelo código do port e por testes sintéticos. A correspondência com o dump do ELF/disco do usuário precisa ser inspecionada quando o relatório local real estiver disponível.
- OV10 foi inspecionado: as montagens encontradas são predominantemente `X1_TEXT_ARRAY_CELL` de buffers mutáveis. Exigem estratégia de tamanho/encoding de arrays de caracteres, não devem ser forçadas no parser de ponteiros atual.
- OV12 foi inspecionado e há dois conjuntos promissores:
  - `rg_disp.c`: 36 nomes em `s_aWepPicTbl_0`, registros `RgWpnPicEntry` de 32 bytes, ponteiro `name` no offset 0;
  - `xrg_event.c`: 41 nomes em `s_aWepTbl_0`, registros `XrgEventWeaponEntry` de 8 bytes, ponteiro `weapon_name` no offset 0.
  As 77 chaves correspondentes existem em `ov12.en.txt`; para transformá-las em índices do extractor, a tabela precisa preservar slots vazios entre registros (8 palavras por registro em `s_aWepPicTbl_0`, 2 palavras por registro em `s_aWepTbl_0`). Ainda não habilitar OV12 antes de implementar testes para o cálculo de stride e para a concordância entre inicializadores e registros explícitos.
- Próxima tarefa: concluir a CI #50927582732 e registrar seu resultado exato; depois implementar o parser OV12 com slots esparsos, validação de layout/quantidade de registros e testes. Manter buffers OV10 e structs OV02 aninhados fora do escopo até investigação específica.


#### Fechamento da CI OV02 — resultado final confirmado

- A GitHub Actions [#50927582732](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50927582732), executada para o commit de código `0122cba134fb1951f8deb10cfa4cb5f972b7c2be`, terminou em **success**.
- Resultados confirmados no log:
  - bridge X1: **28 testes**, todos passaram;
  - adaptador font-aware: **17 testes**, todos passaram;
  - sintaxe PowerShell 5.1: success;
  - Configure Windows: success;
  - Build Windows x86_64: success;
  - CTest: **9 testes selecionados, 0 falhas**. `test_text_forms` e `test_zr_image_replace_default` foram marcados `Skipped`. O primeiro continua dependendo dos packs de dados locais do usuário; a CI não realizou o round-trip das tabelas reais do usuário.
- O arquivo `zohar-0.4.1-windows-x86_64.zip` foi gerado. O artefato `zohar-windows-x86_64`, ID `17491743417`, foi enviado e retido com **32.964.389 bytes**. O job `release` terminou como `skipped`; nenhuma Release pública foi criada.
- Portanto, o código OV02 está validado pela CI no mesmo nível sintético/Windows descrito acima. Isso não substitui dump real do usuário, codec real, `zmod diff`/`zmod check` ou teste em jogo.

- O commit documental `dfc938d4cc1fd49e5dcca1048de6e400686e3bc1` havia registrado o workflow como em andamento; esta seção supersede aquele estado. A branch de código validada continua sendo `0122cba` e, após esse registro documental, o HEAD de `work/ptbr-compat` é o novo commit deste handoff.

### 22/12/2026 — ampliação do mapa de textos executáveis do OV12

#### Estado Git e upstream confirmados
- Branch exclusiva: `work/ptbr-compat`.
- HEAD de código desta etapa: `bc0c299470ea57c71aa4408c183f44913bd8d2ee`.
- Comparação atual: **137 commits à frente e 0 atrás** de `main`; `main` permanece em `edad942ec37448c0740d9e282a8aaea24f88583e`.
- O upstream `OpokXeno/project-zohar` continua na release estável 0.4.1, tag `edad942ec37448c0740d9e282a8aaea24f88583e`, com quatro commits adicionais até `93fcacb9dc84c976522e223a1f2bb8d5d715a753`. Os quatro commits (#129, #130, #132 e #133) já estão portados: os blobs dos 15 arquivos afetados (implementação e testes) foram comparados com o upstream e estavam idênticos. Não foi necessário merge, rebase ou alteração de base.
- O commit de código anterior `bd1dc8fe1f001b42a11195661c3412571d800db3` foi validado pela CI #50929663429 com success. A execução compilou o Windows x86_64 e gerou o artefato de CI ID `17492942581`. Os testes Python do bridge (31) e do adaptador (18) passaram. CTest selecionou 9 casos: 7 passaram e 2 foram explicitamente skipped (`test_text_forms` e `test_zr_image_replace_default`). Job `release` skipped; nenhuma Release pública foi criada.

#### Mapa OV12 por endereço do ELF adicionado
- Fonte de metadados fixada: `OpokXeno/xsg-i-decomp/config/symbols/ov12.renames.json`, commit `5c0dc1cc877a11e797464171b2ce85fbcf2f174d`.
- Criado `tools/translation/x1_ov12_elf_text_addresses.json` com 86 endereços recuperados e 86 chaves distintas existentes em `games/x1/text/ov12.en.txt`. A normalização reproduz exatamente a função `snake()` do `tools/port/text_pass.py`; não foi usado fuzzy matching ou semelhança entre textos.
- As 86 correspondências incluem nomes de armas, rótulos de pausa/modo difícil, mensagens de seleção AGWS, formato de dano e outras strings do programa. Os 41 nomes `event_weapon_*_name` coincidem com os IDs já mapeados estruturalmente por `s_aWepTbl_0`, permitindo ao bridge conferir o endereço da string e o índice do campo de ponteiro em conjunto. As 36 entradas `rg_disp_s_a_wep_pic_tbl_*` continuam mapeadas pelo layout estrutural de `s_aWepPicTbl_0`.
- Com as duas tabelas estruturais (77 chaves) e o mapa por endereço (86 chaves, 41 sobrepostas), a cobertura estática potencial é **122 das 123 chaves** do `ov12.en.txt`. A única chave ainda sem associação por esses métodos é `rg_robot_spec_unarmed`. Isto é cobertura de chaves/candidatos, não prova de que o dump da ISO local contenha ou altere todas essas strings.
- `tools/translation/x1_ovl_table_bridge.py` agora carrega o mapa por padrão no modo `--family ov12`, valida schema/endereço/tipo e entrega o mapa ao `build_report`. Quando um endereço recuperado e uma associação estrutural aparecem na mesma linha, as chaves precisam concordar; divergência é reportada como ambiguidade, nunca escolhida silenciosamente.
- Adicionados quatro testes unitários: integridade e unicidade dos 86 endereços; uso de chave existente; concordância address+pointer-index; mapeamento por endereço com owner ainda não catalogado; recusa de conflito entre endereço e ponteiro.
- Atualizado `docs/x1/translation-diagnostics.md` com o novo alcance e as limitações. Relatórios extraídos do dump continuam locais e não devem ser commitados.

#### Validação pendente deste commit
- Commit: `bc0c299470ea57c71aa4408c183f44913bd8d2ee` — `tools: map OV12 executable text by recovered ELF addresses`.
- GitHub Actions [#50946035441](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50946035441) foi criado para o HEAD acima. No momento desta atualização, o job Windows x86_64 está em andamento e ainda não há conclusão nem resultado final do CTest. **Não declarar esta mudança validada até consultar o run completo.**
- O novo mapa e as quatro regressões ainda não foram testados com um `rows.json` real da ISO do usuário; nenhum ISO, patch, dump ou conteúdo protegido foi recebido ou incluído.
- Não houve `zmod diff`, `zmod check`, importação final do mod, nem teste visual/no jogo após estes mapeamentos.

#### Próxima tarefa
1. Consultar a conclusão do run #50946035441 e confirmar no log a quantidade exata de testes Python, o Build Windows, CTest e o pacote de CI. Registrar os casos skipped; não os contar como aprovados.
2. Se o bridge falhar, corrigir a asserção/regra com base no log e executar novamente antes de declarar o marco concluído.
3. Depois de CI verde, atualizar este registro com o resultado final e revisar a redação dos limites OV12 em `docs/x1/translation-diagnostics.md`.
4. Continuar com o primeiro dump local de OV12 apenas quando o usuário quiser executá-lo; pedir somente contagens/linhas necessárias, nunca ISO ou patch.
5. Em seguida, investigar `rg_robot_spec_unarmed` e as estruturas OV12 restantes. Manter buffers mutáveis OV10 e structs aninhadas OV02 fora da ponte de ponteiros até que seus tamanhos/strides e codificação sejam demonstrados.
6. Prioridade maior continua a cobertura da tradução PT-BR de Episode I e, depois de consolidada, a adaptação dos Episodes II e III. Não iniciar CRT, shaders, overlays visuais ou RetroAchievements.


### 22/12/2026 — fechamento do mapeamento de texto executável OV12 e OV11

#### Estado Git e limites preservados
- Branch de trabalho exclusiva: `work/ptbr-compat`.
- HEAD de código: `ab61ef1f5a801ca12641402368763656d6cc1fb1` — `tools: map remaining OV11 casino text by recovered addresses`.
- HEAD da branch após a atualização documental: `3fc9fea9f5dc0923c8652201ac33b85939804fbd`; HEAD de código: `ab61ef1f5a801ca12641402368763656d6cc1fb1`. Comparação com `main`: **141 commits à frente, 0 atrás**. `main` continua em `edad942ec37448c0740d9e282a8aaea24f88583e`.
- Nenhuma alteração no upstream `OpokXeno/project-zohar`, em `main`, em tags ou releases. Nenhum merge, rebase ou force-push foi executado.
- A auditoria do upstream/decomp continua usando as fontes públicas fixadas no commit `5c0dc1cc877a11e797464171b2ce85fbcf2f174d`; nenhum ISO, patch, dump local ou asset protegido foi recebido ou commitado.

#### OV12 — todas as 123 chaves com candidatos de mapeamento
- O mapa `tools/translation/x1_ov12_elf_text_addresses.json` contém agora **87 endereços para 87 chaves distintas** de `games/x1/text/ov12.en.txt`.
- 86 entradas vêm da conversão exata dos nomes de símbolos recuperados em `config/symbols/ov12.renames.json`, usando a função `snake()` de `tools/port/text_pass.py`. Não houve fuzzy matching.
- A última chave, `rg_robot_spec_unarmed`, foi associada a `0x00a4f5e0) a partir de `config/objects/ov12.layout.json`: o layout fixa a seção `.data` de `ov12/rg_robot_spec` em `0x00a4f5e0..0x00a4f5e8`, exatamente oito bytes. O código-fonte recuperado contém o literal `"UNARMED"` com sete bytes ASCII mais terminador NUL, correspondendo a essa extensão de oito bytes. A fonte e o raciocínio estão registrados no próprio JSON.
- As duas tabelas estruturais continuam cobrindo 36 nomes em `s_aWepPicTbl_0` e 41 nomes em `s_aWepTbl_0`. As 41 chaves de evento se sobrepõem ao mapa de endereços e são conferidas em conjunto; as 36 labels de picture continuam estrutural-only.
- União dos mapeamentos estruturais e por endereço: **123/123 chaves distintas** de `ov12.en.txt`. Isso representa cobertura estática dos identificadores existentes, não comprova que o dump de uma ISO local exponha todas as linhas nem que uma tradução já tenha sido importada/exibida no jogo.
- Adicionado teste para o endereço final de `rg_robot_spec_unarmed`; a validação do schema agora espera 87 endereços.

#### OV11 — as 69 chaves da tabela mapeadas
- Criado `tools/translation/x1_ov11_elf_text_addresses.json` com nove pares endereço/chave distintos e exatos, derivados de `config/symbols/ov11.renames.json` no commit decomp fixado acima. Os nomes são normalizados pela mesma função `snake()`; nenhuma semelhança textual é usada.
- As nove entradas são os quatro prompts de aposta de poker, aviso de moedas esgotadas, continuar partida, double-or-nothing, comprar moedas e sair:
  - `00a0c130` → `poker_play5_coins_text`;
  - `00a0c150` → `poker_play10_coins_text`;
  - `00a0c170` → `poker_play30_coins_text`;
  - `00a0c190` → `poker_play100_coins_text`;
  - `00a0c1d8` → `poker_no_more_coins_text`;
  - `00a0c1f8` → `poker_continue_game_text`;
  - `00a0c208` → `poker_double_or_nothing_text`;
  - `00a0c358` → `coin_exchange_buy_coins_text`;
  - `00a0c380` → `coin_exchange_exit_text`.
- `tools/translation/x1_ovl_table_bridge.py --family ov11` agora valida o schema, os endereços, as chaves e combina o mapa com as 60 células estruturais `x1_ViewerText[record].text[field]`.
- A união dos 60 slots de galeria e dos nove endereços cobre as **69/69 chaves** de `ov11.en.txt`. Foram adicionados testes para a cobertura do conjunto e para o mapeamento dos nove rows via endereço ELF.
- `docs/x1/translation-diagnostics.md` foi atualizado: a tabela destino é `text/casino.csv`, agora cobrindo galeria, poker e exchange. A conclusão de 69/69 é estática e ainda depende de validação contra dump local para confirmar exposição/ordem das linhas reais.

#### Arquivos/commits deste bloco
- `7649354e76c3c7040aca65d58e901e41cff1b17b` — `tools: map final OV12 robot-spec literal address`.
- `ab61ef1f5a801ca12641402368763656d6cc1fb1` — `tools: map remaining OV11 casino text by recovered addresses`.
- Arquivos OV11: novo `tools/translation/x1_ov11_elf_text_addresses.json`; atualização do bridge, dos testes e de `docs/x1/translation-diagnostics.md`.
- Arquivos OV12: mapa por endereço, bridge, testes e diagnóstico atualizados no commit anterior.

#### Validação CI — pendente no momento deste registro
- Os runs `#50946035441` (commit `bc0c299`) e `#50946853726` (commit `7649354`) foram encerrados como **cancelled** quando commits mais novos atualizaram a mesma branch. Eles não representam falhas de teste nem validações completas.
- A execução atual é [#50947258333](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50947258333), associada ao HEAD `ab61ef1f5a801ca12641402368763656d6cc1fb1`.
- Na consulta deste registro, o job Windows x86_64 permanecia em andamento na etapa `Configure). Já terminaram com success: checkout/setup Python, testes do bridge overlay-to-table, testes do adaptador font-aware, verificação sintática PowerShell 5.1, instalação de ferramentas Windows e restore da biblioteca de decodificação de filmes.
- Build, CTest sintético, criação e upload do artefato ainda não tinham resultado final. Consultar os logs depois da conclusão e registrar os números reais. Não declarar este marco validado apenas porque os testes Python iniciais passaram.
- Os runs anteriores aprovados (#50929663429 e #50927582732) validam commits anteriores, não substituem a CI do HEAD `ab61ef1`.
- O handoff desta etapa foi salvo no commit documental `3fc9fea9f5dc0923c8652201ac33b85939804fbd`; a documentação está excluída do gatilho de CI, portanto esse commit não altera o código testado no run #50947258333.


#### Extensão adicional do bridge: funções com uma única chave de texto

- A CI #156 (run 51980274845), sobre o commit f787d45a73e8e22e6934266e3f394717c31633f6, concluiu com sucesso: testes Python, checks PowerShell 5.1, Configure, Build e testes de conversores sintéticos passaram. O arquivo de build foi armazenado como artefato interno de Actions; não houve publicação de GitHub Release.
- Uma segunda classe de chamadas em OV02 usa x1_text(X1_TEXT_OV02_...) diretamente dentro de uma função, e não uma célula de array. Nesses casos txfam_ovl registra a função que referencia a string; a ordem exportada é um deslocamento de instrução, não um índice de array, portanto não pode ser tratado como ponteiro-array.
- Foi preparada a função parse_single_direct_text_call_functions: ela analisa os corpos das funções nas mesmas fontes OV02, ignora comentários/literais e só aceita funções que chamam uma única chave OV02 distinta. O build_report só aceita o resultado quando o dump local contém exatamente uma linha para aquele owner e não há metadados de tabela concorrentes. Funções com múltiplas strings ou múltiplas linhas extraídas são recusadas, não associadas por ordem presumida.
- O mapa de código-fonte que os testes esperam inclui HddInstallSync → title_hdd_install_install_screen_font_text; x1_tskUmnMailExWin → mail_number_tag_text; x1_tskUmnPluginList → plugin_list_title_text; x1_tskUmnSimulationInfo → simulation_period_text; x1_tskUmnSimulationList → simulation_info_title_text; x1_tskUmnDataBaseName → data_base_row_tag_text; x1_tskUmnDataBaseMenu → data_base_menu_tag_text; x1_tskUmnDataBaseKeyWord → umn_guno_data_base_get_data_base_number_tag_text.
- Foram preparados testes para verificar o conjunto exato dessas funções, provar que o deslocamento de instrução não é usado como índice de array e recusar owners com mais de uma linha extraída. Esta extensão está incluída no próximo commit; a CI específica dessa nova extensão ainda precisa ser executada.
- Esses mapeamentos adicionais aumentam a cobertura estática potencial, mas não provam que a ISO local contenha as strings em PT-BR. A confirmação só pode ocorrer após o dump OV02 local e a revisão de cada linha mapeada.


#### Arrays de caracteres fixos e pipeline local de importação

- Foi preparada uma terceira extensão de `tools/translation/x1_ovl_table_bridge.py` para mapear buffers fixos de caracteres apenas quando o código-fonte contém, no mesmo arquivo, uma declaração `char name[N] = X1_TEXT_ARRAY(X1_TEXT_OV02_KEY)` e o registro `X1_TEXT_ARRAY_CELL(name, X1_TEXT_OV02_KEY)` com a mesma chave. Contagem/tamanho fixo, nome de owner e chave precisam concordar; divergências ou duplicações são recusadas.
- Os cinco owners simples encontrados na fonte são `sikaku_1` (`tsk_umn_mail_pas_sikaku_1`), `text_2` (`tsk_umn_mail_pas_text_2`), `x1_mailHistoryCaption` (`mail_history_caption`), `msg00_1_00A10C48` (`tsk_umn_plugin_pas_msg00_1_00_a10_c48`) e `msg00_4` (`umn_guno_data_base_get_msg00_4`). Cada owner só será correlacionado se o dump real da ISO contiver exatamente uma linha; um owner com várias linhas é recusado porque o offset de instrução não é índice de array.
- `x1_mailSetCancelCaption` e `x1_mailReplyBackCaption` são intencionalmente excluídos: o código do jogo modifica bytes em posições fixas dessas legendas durante a execução. A identidade da chave do buffer não basta para provar que uma substituição PT-BR preserva esses offsets; é necessária uma análise de layout separada.
- O teste OV02 agora cobre os 62 ponteiros estáticos (45 anteriores + 17 dos três structs de e-mail), as oito funções com uma única chave de texto, os cinco owners de arrays fixos, aliases dos nomes de grupo e a recusa de múltiplas linhas/alterações de layout/chaves inconsistentes.
- Foi preparado `tools/translation/x1_ov02_local_audit.ps1`, um pipeline PowerShell 5.1 executado uma única vez no computador do usuário. Ele lê a ISO em modo somente leitura via `txfam_ovl.py dump`, gera um relatório local de mapeamento OV02, extrai `text/title-and-terminal.csv` do pack convertido isolado, usa `x1_text_import_adapter.py` com `txcodec.py`, e só cria uma pasta de mod local quando não há recusas inesperadas nem avisos de codec; então executa `zmod diff` e `zmod check`.
- O runner não usa Git, não inicia/fecha o jogo, não instala mod, não cria ZPK, não altera ISO, `%APPDATA%\\zohar` ou packs ativos. Os processos nativos capturam stdout/stderr separadamente via `System.Diagnostics.Process` e `ReadToEndAsync()`, evitando que avisos de stderr sejam confundidos com falhas do PowerShell 5.1. Saídas completas ficam apenas em logs locais; erros no console mostram código de saída e caminho do log, não o conteúdo extraído. Dumps, CSVs e relatórios com texto extraído ficam em `WorkRoot\\logs` no computador do usuário; somente contagens e estados resumidos devem voltar ao chat. A ferramenta e seus marcadores de segurança serão validados na próxima CI antes de pedir a execução local.
- O pipeline importa somente o texto que estiver realmente presente no ISO local e que seja mapeado para uma chave do catálogo. Não introduz traduções manuais, não inclui linhas ocultas e não aceita automaticamente linhas com warnings/codec incerto.
- A primeira execução da CI #157 (run 51982425779, commit f62b3c3f0c3104ad14e75fd4962ba391a27b9de5) detectou dois problemas no teste do bridge: a validação de aliases recebia apenas os catálogos de ponteiros no teste legado, e a contagem das linhas de owners simples usava o nome bruto antes de normalizar aliases. A correção agora passa também os catálogos OV02 de função/array ao teste e normaliza o owner antes da contagem. Essa correção ainda aguarda nova CI; a CI #157 não chegou à etapa de compilação.

#### Próxima etapa técnica
1. Fechar a CI #50947258333 e registrar os resultados exatos de testes Python, Configure, Build, CTest, artifact e job release (o esperado continua ser release skipped; não publicar release).
2. Fazer o primeiro teste com o dump local de OV11/OV12 somente quando o usuário quiser executar os comandos na própria máquina. Pedir apenas informações/linhas necessárias do relatório; nunca pedir nem receber ISO ou patch.
3. Próximo candidato de código: OV10 (card game). Uma triagem inicial encontrou **11 correspondências exatas** entre nomes do mapa público `ov10.renames.json` e chaves existentes de `ov10.en.txt`, dentre 416 chaves. São candidatos por endereço; ainda não foram adicionados ao bridge nem testados. Validar os símbolos/linhas e a associação de endereços antes de implementar.
4. Continuar excluindo os buffers mutáveis `X1_TEXT_ARRAY_CELL` de OV10 do mapeamento de ponteiros até comprovar tamanho, owner, encoding e regra de escrita. Não inferir estrutura apenas do nome da variável.
5. Depois do OV10, priorizar os textos de tabelas de dados, scripts/cenas, fontes/glyphs e assets gráficos do Episode I. Episodes II e III vêm depois da consolidação de Episode I. Não desenvolver filtros CRT, shaders, overlays visuais ou RetroAchievements.
6. Nenhum adaptador executado com `txcodec.py` real, CSV-base local, `zmod diff`, `zmod check` ou teste visual/no jogo foi realizado neste bloco.


### 21/12/2026 — OV10 mapeado, upstream conferido e CI Windows confirmada

#### Estado atual do Git e upstream
- Repositório de trabalho: `mYagoSec/project-zohar-ptbr`; branch: `work/ptbr-compat`.
- HEAD de código observado em 21/12/2026 às 22:55 (horário local): `9c97caf57a2af00253adcfbbe08db46a2ca8518a` — `tools: map verified OV10 card-game text addresses`.
- A contagem de **143 commits à frente e 0 atrás** refere-se à comparação feita no HEAD de código `9c97caf`; os commits documentais desta sessão alteraram somente `PROJECT_HANDOFF.md` e não mudaram o código, a base ou o estado de sincronização upstream.
- A comparação de `work/ptbr-compat` com `main` confirmou **143 commits à frente e 0 atrás**. A base/merge-base e `main` continuam em `edad942ec37448c0740d9e282a8aaea24f88583e`. Não houve merge, rebase, force-push, alteração de base ou commit em `main`.
- A release estável mais recente do upstream continua sendo `0.4.1`, publicada em 20/12/2026. A tag `0.4.1` aponta para `edad942ec37448c0740d9e282a8aaea24f88583e`; o `main` de `OpokXeno/project-zohar` está em `93fcacb9dc84c976522e223a1f2bb8d5d715a753`.
- Foram conferidos os quatro commits upstream posteriores à tag `0.4.1`: `118717648cd96bbe3a746603e05a8b2e804bf6ad` (#129, texturas de efeitos do Episode II), `ddedf6f330b656f96f5caf5cdf4dbd887dc7961c` (#130, linhas SEF do Episode III), `b8a2e73f658c2104c275ecf19a394ee2f0e72724` (#132, ordem de sombras da fonte HD do Episode I) e `93fcacb9dc84c976522e223a1f2bb8d5d715a753` (#133, padding por célula das fontes do Episode III).
- Os blobs dos **15 arquivos** alterados por esses quatro commits foram comparados entre `work/ptbr-compat` e o `main` upstream e estavam idênticos. As mudanças relevantes já estavam portadas; não foi necessária nova sincronização. O repositório original permaneceu somente para leitura.

#### OV10 — mapeamento estático do card game
- Commit de implementação: `9c97caf57a2af00253adcfbbe08db46a2ca8518a`.
- Foram adicionados 11 mapeamentos exatos de endereços ELF para chaves existentes em `games/x1/text/ov10.en.txt` (416 chaves no total). Os endereços derivados de `config/symbols/ov10.renames.json` foram verificados contra as extensões `.rodata` em `config/objects/ov10.layout.json`, ambas as fontes do repositório público `OpokXeno/xsg-i-decomp`, commit fixado `5c0dc1cc877a11e797464171b2ce85fbcf2f174d`.
- As 11 chaves são: `card_help_label`, `card_text_line_font_code`, `card_unowned_row_text`, `card_deck_caption`, `card_junk_caption`, `card_play_discard_prompt`, `cgp_discard_two_prompt`, `cgp_discard_one_prompt`, `cgp_block_event_prompt`, `cgp_block_further_prompt` e `cgp_block_select_card_hint`.
- O bridge `tools/translation/x1_ovl_table_bridge.py` agora aceita `--family ov10`, valida schema, endereços, evidências `.rodata`, limites dos segmentos e presença das chaves na tabela de texto. O adaptador `tools/translation/x1_text_import_adapter.py` encaminha OV10 para `card-game.csv` e preserva a codificação/font face do programa (`font1`).
- Testes adicionados ao bridge verificam as 11 associações exatas, unicidade, endereço dentro da região `.rodata`, existência das chaves entre as 416 da tabela e o mapeamento sintético das 11 linhas. O teste do adaptador confirma o destino `card-game.csv` e o uso de `font1`.
- Buffers graváveis e dados de `.data`/`.bss` continuam excluídos. Nenhum mapeamento foi inferido por semelhança textual ou fuzzy matching. As 11 entradas cobrem apenas uma parte da tabela; não representam tradução integral do card game.

#### CI do HEAD atual — resultado confirmado
- Run: [GitHub Actions #50949064382](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/50949064382), evento `push`, HEAD `9c97caf57a2af00253adcfbbe08db46a2ca8518a`. Resultado geral **success**.
- Job `windows-x86_64`: **success**. Teste do bridge: **40 testes Python passaram**. Teste do adaptador font-aware: **19 testes Python passaram**. O parse sintático do script PowerShell 5.1 passou. Configure, Build e geração do pacote Windows passaram.
- CTest selecionou nove casos: `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert`, `test_game_convert`, `test_text_forms` e `test_zr_image_replace_default`. **Sete passaram e dois foram skipped** (`test_text_forms` e `test_zr_image_replace_default`); o resumo literal do CTest foi `100% tests passed, 0 tests failed out of 9`, em 14,61 s. Os dois skipped não devem ser contados como aprovados. O teste `test_x1_font_hd_shadow` não aparece entre os nove casos desta execução e, portanto, não é declarado executado aqui.
- Artefato: `zohar-windows-x86_64.zip`, ID `17502038540`, tamanho `32.964.429` bytes; SHA-256 do ZIP do artefato: `23c20bec7decd2843ed8d8400cdc5c29bf29d0f2aafc98cc35ba8222eb18e89d`. O pacote de distribuição gerado internamente foi `zohar-0.4.1-windows-x86_64.zip`.
- Job `release`: **skipped**. Nenhuma GitHub Release foi criada ou publicada.
- A CI anterior do OV11/OV12, #50947258333 (HEAD `ab61ef1`), também terminou em success; os runs #50946035441 e #50946853726 foram cancelados por commits posteriores e não contam como validações.

#### Estado funcional e limites que permanecem
- OV10 está implementado e validado por testes sintéticos/CI Windows. Ainda não houve execução de `txfam_ovl.py dump` sobre o disco local do usuário, nem validação do relatório OV10 com rows reais.
- Ainda não foi executado o adaptador com o `txcodec.py` real, CSV-base extraído pelo `zmod extract`, `zmod diff`, `zmod check`,  geração/instalação de um mod PT-BR real ou teste visual/no jogo da tabela `card-game.csv`.
- Os mapeamentos MAIN, OV01, OV02, OV10, OV11 e OV12 são infraestrutura para extrair/associar valores do disco local; eles não criam por si só um mod traduzido. A correspondência com os dados reais do usuário e a revisão de cada string continuam necessárias.
- Nenhuma ISO, patch, dump local, asset de jogo ou outro dado protegido foi recebido ou commitado. Continuar a não solicitar esses arquivos; relatórios com strings extraídas permanecem locais.

#### Próxima tarefa — plano anterior, substituído em 22/12/2026
1. Avançar com a validação local do bridge no Episode I usando a ISO de referência já registrada acima, sem pedir novamente seu caminho. Executar `txfam_ovl.py dump` pelo extractor externo e gerar os relatórios das famílias MAIN, OV01, OV02, OV10, OV11 e OV12 somente na máquina do usuário. Solicitar, quando necessário, apenas contagens, status de linhas não mapeadas/ambíguas/conflitantes e mensagens de erro — nunca o JSON bruto com strings extraídas.
2. Em seguida, validar o fluxo completo do adaptador com `txcodec.py` e o CSV-base da mesma build/data set do Zohar; comparar com `zmod diff` e validar com `zmod check` antes de considerar qualquer override utilizável.
3. Continuar a cobertura de Episode I em ordem baseada em evidência: tabelas do programa, dados, scripts/cenas, fontes/glyphs e imagens/texturas. Não expandir mapeamentos para buffers graváveis sem conhecer tamanho, encoding e regra de escrita; não usar associação aproximada.
4. Plano daquela data: Episodes II e III ainda apareciam no escopo final. **Esse plano foi substituído em 22/12/2026** pelo escopo exclusivo de Episode I descrito no topo deste handoff. Preservar os quatro commits upstream portados; não ampliar suporte X2/X3 nesta fase. RecompLauncher continua local e opcional; não implementar CRT, shaders, overlays ou integração pública.
5. Antes de encerrar a próxima etapa relevante, atualizar este handoff com resultados reais de dump, adaptador, diff/check e CI — distinguindo sempre testes sintéticos de validação no jogo.


### 21/12/2026 — caminho da ISO local registrado e estimativa de progresso

- O usuário informou o caminho fixo da ISO USA de Xenosaga Episode I: `C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso`. Esse caminho está registrado na seção Episode I deste handoff e em `docs/x1/translation-diagnostics.md`. Reutilizar automaticamente; não perguntar novamente enquanto o arquivo existir nesse local.
- O procedimento local foi documentado com o extractor público `JessiGodsibb/Xenosaga1PythonExtractor` (Python 3.9+), clone opcional do fork `work/ptbr-compat`, geração de `x1-rows.json`, bridge das famílias MAIN/OV01/OV02/OV10/OV11/OV12 e uma tabela PowerShell de contagens agregadas. ISO, `rows.json` e relatórios `*-map.json` permanecem na máquina do usuário; solicitar somente contagens/status/erros.
- Corrigida uma instrução de importação em `docs/x1/translation-diagnostics.md`: o CSV de saída da família OV10 deve ser `text/card-game.csv`, não `text/title-and-terminal.csv`.
- Estimativa de progresso global nesta data: **aproximadamente 30%**, como avaliação orientativa por marcos funcionais (não por volume de código). Referência por área: infraestrutura/build/testes compartilhados ~85%; Episode I ~35%; Episode II ~5%; Episode III ~10%; integração local RecompLauncher ~40%. A infraestrutura tem peso menor que a conclusão funcional dos três episódios no percentual geral.
- Motivo da estimativa: o Episode I já converte e inicia na ISO do usuário e mostra parte da tradução; há mapas e ferramentas para várias famílias de texto, mas os mapeamentos reais ainda não foram validados pelo dump local, o adaptador ainda não gerou um mod PT-BR real e fontes/glyphs, tabelas de dados e imagens/texturas continuam incompletas. Episode II ainda não foi validado ponta a ponta com a tradução; Episode III ainda não teve o mod `.zpk` instalado/testado; o manifesto RecompLauncher não foi testado em uma sessão local real.
- HEAD da implementação validada continua em `9c97caf57a2af00253adcfbbe08db46a2ca8518a`. Imediatamente antes desta atualização documental, a branch estava no commit `3a02b129b147ea932c4a7aac5135470f67b9d78f`, **153 commits à frente e 0 atrás** de `main`; merge-base `edad942ec37448c0740d9e282a8aaea24f88583e`. Esta atualização acrescenta somente documentação; não altera o código, a base ou a sincronização upstream.
- Próximo marco concreto registrado naquela data: executar o dump e gerar os seis relatórios. **Plano histórico superado** pela nova pré-verificação `cli.py region` descrita na entrada de 22/12/2026.

### 22/12/2026 — escopo reduzido para concluir somente o Episode I

- O usuário decidiu que não quer esperar pela trilogia inteira. A prioridade única agora é concluir Xenosaga Episode I com a tradução PT-BR integrada e validada.
- Episode II fica adiado até o usuário estar perto de começar a jogá-lo. Episode III sai do escopo atual: já existe um mod PT-BR .zpk para Project Zohar e não devemos recriar uma solução sem uma lacuna concreta.
- O RecompLauncher deixa de ser uma frente independente. Só será ajustado o mínimo necessário para iniciar a build local, caso o usuário precise disso.
- O trabalho anterior de X2/X3 e a instrumentação ARX compartilhada continuam no histórico da branch; não remover alterações antigas sem motivo, mas não expandir essas áreas nesta fase.
- A estimativa global anterior de aproximadamente 30% considerava três episódios e tarefas adicionais, portanto **não representa o progresso do objetivo agora definido**. Daqui em diante, qualquer percentual deve se referir exclusivamente aos marcos funcionais do Episode I e ser apresentado como estimativa, nunca como medição exata.
- Estado do Episode I preservado: a conversão já foi testada em jogo e parte da tradução aparece; o bridge possui famílias MAIN, OV01, OV02, OV10, OV11 e OV12; porém o dump real da ISO local, o adaptador com txcodec.py real, zmod diff, zmod check, o mod PT-BR final e a cobertura de fontes/assets ainda não foram concluídos.
- Comparação consultada antes deste bloco: 164 commits à frente e 0 atrás de `main`; merge-base `edad942ec37448c0740d9e282a8aaea24f88583e`. O commit documental desta continuação não representa validação de código.
- O checkpoint anterior a esta continuação registrava work/ptbr-compat com **159 commits à frente e 0 atrás** de `main`, merge-base `edad942ec37448c0740d9e282a8aaea24f88583e` e HEAD `84c068788ea2dc0c516270a11b57f5f12daab0be`. Depois dele, os commits documentais `3bf5db35064875630c3022949330abf7727e8453` e `197821ac03551ad5e35c37bf23d295fc765c4b7a` levaram a comparação confirmada para **161 à frente e 0 atrás**. Esta atualização também é exclusivamente documental. O último commit de código continua sendo `9c97caf57a2af00253adcfbbe08db46a2ca8518a`, validado no run #50949064382. Nenhum desses commits de documentação é prova de build/teste.
- A release upstream consultada continua sendo Project Zohar **0.4.1**, publicada em 20/12/2026. Não foi identificada uma atualização posterior nesta verificação.
- Confirmado o repositório canônico do extractor como [JessiGodsibb/Xenosaga1PythonExtractor](https://github.com/JessiGodsibb/Xenosaga1PythonExtractor). Foi confirmado no código que `txfam_ovl.py dump --iso ... --out ...` continua suportado e gera as linhas de overlay consumidas pelo bridge; o extractor também ganhou o catálogo/editor geral, que é um fluxo distinto. Para `cli.py region` e `txfam_ovl.py dump`, os módulos envolvidos usam apenas biblioteca padrão e não exigem instalar `requirements.txt`. `cli.py region` deve ser executado primeiro e revisado antes do bridge: identifica o boot, imprime SHA-256 do executável, contagem da tabela de símbolos e inventário de overlays, mas o rótulo USA é baseado no nome do boot e não prova por si só que a imagem/overlays sejam retail intactos. O nome da pasta local Xenosaga1PythonExtractor permanece igual.
- O usuário tentou executar o procedimento anterior em Windows PowerShell 5.1 e recebeu `git : O termo 'git' não é reconhecido`; não presumir que Git esteja instalado ou no PATH. O erro não indica problema na ISO ou no Python: a execução parou antes de `python --version` e `cli.py region`, portanto ainda não há resultado da inspeção da mídia. Foi confirmado que o ZIP oficial da branch `main` do extractor contém `cli.py`, `region.py` e `txfam_ovl.py`; a documentação foi ajustada para baixar e extrair com `Invoke-WebRequest`/`Expand-Archive`, sem Git. O mesmo caminho ZIP sem Git foi documentado para o fork `work/ptbr-compat`.

### 22/12/2026 — extractor preflight: TOC parser exception and safe fallback

- O usuário baixou o ZIP oficial de `JessiGodsibb/Xenosaga1PythonExtractor` sem Git. Python 3.12.10 foi encontrado; os `SyntaxWarning` de sequências de escape em docstrings não interromperam a execução.
- `cli.py region --iso ...` abriu a ISO via ISO9660, entrou na leitura das cadeias e falhou ao analisar `XENOSAGA.00`: `TocError: XENOSAGA.00: bad file name at 0x029116`. O comando não imprimiu o relatório porque `region.info()` só chama `report()` depois de todos os TOCs disponíveis terem sido analisados. Esse erro indica incompatibilidade/falha na validação do TOC pelo parser atual; sozinho, não prova corrupção da ISO, não identifica a região e não comprova que o executável seja retail.
- Inspeção do código canônico confirmou que `txfam_ovl.py dump` é independente do parser TOC: `ovltext.executables()` enumera o boot ELF e os overlays de raiz através de `IsoImage.files`; o dump não chama `ChainReader` nem `parse_toc`. Ainda assim, o bridge de endereços estáticos só deve ser usado depois de um probe separado confirmar `build=usa`, `boot=SLUS_204.69`, tabela de símbolos não vazia e presença de `OV01.OVL`, `OV02.OVL`, `OV10.OVL`, `OV11.OVL` e `OV12.OVL`.
- Foi atualizada a documentação `docs/x1/translation-diagnostics.md` com esse fallback: recolher metadados do boot/overlays sem interpretar os TOCs; somente se o probe passar, executar o dump read-only das strings de executáveis. O relatório JSON e os textos extraídos continuam locais em `%TEMP%`; solicitar apenas metadados, contagens e erros, nunca o JSON bruto.
- Estado desta checagem: **ainda não há resultado do probe de metadados nem do dump real**. Não foi gerado mapa, não foi executado adaptador, `zmod diff` ou `zmod check`, e nenhum asset/ISO foi alterado. O próximo retorno esperado é o metadado do boot (SHA-256 e símbolos), a lista de overlays e, caso o probe passe, a contagem agregada do dump.
- Nenhuma alteração foi feita no extractor upstream, na ISO ou em arquivos do jogo. Esta etapa é documental/investigativa e não tem CI de código associado.

### 22/12/2026 — metadata local aprovada e primeiro dump real dos executáveis

- O usuário executou o fallback PowerShell 5.1 após a exceção do TOC. A ISO foi identificada pelo extractor como `build=usa`, boot `SLUS_204.69`, executável de 3.441.932 bytes, SHA-256 `68ac83ce8deff9b6a1c36fe5d188a6603041379c1518523a705b7328a9ace6df` e tabela `.symtab` com 9.924 entradas. O guard do script aceitou as cinco overlays exigidas: `OV01.OVL`, `OV02.OVL`, `OV10.OVL`, `OV11.OVL` e `OV12.OVL`.
- `txfam_ovl.py dump` executou com sucesso e produziu **8.660 linhas reais** no arquivo local `%TEMP%\x1-ovl-rows-0407b0579e474735bf32ef87d4da0f90.json`. Distribuição: `SLUS_204.69` 4.000; `OV01.OVL` 2.218; `OV02.OVL` 132; `OV10.OVL` 564; `OV11.OVL` 71; `OV12.OVL` 1.675. Fontes: `field` 8.262, `battle` 315 e `ascii` 83. Categorias: Battle HUD 1.456; Card game 564; Casino 71; Enemies 130; Field menu & system 4.000; Items & equipment 397; Robot battles 1.675; Skills & ether 235; Title / install / U.M.N. UI 132.
- As advertências `SyntaxWarning` em docstrings no Python 3.12.10 não impediram a execução. O dump é read-only e não acessa a tabela binária `XENOSAGA.00`; por isso, ele pode ser concluído mesmo que `cli.py region` continue falhando no parser TOC.
- Esse resultado confirma a disponibilidade do dump do executável principal e dos overlays usados pelas seis famílias do bridge, mas **não prova ainda** que cada mapeamento estático aponta para a linha correta nem que a ISO inteira/TOCs são válidos. A identidade USA é baseada no boot/arquivos esperados; o SHA-256 foi registrado para comparação futura com uma referência conhecida, não classificado sozinho como hash oficial retail.
- O próximo passo é gerar localmente os seis relatórios `main`, `ov01`, `ov02`, `ov10`, `ov11` e `ov12` usando `tools/translation/x1_ovl_table_bridge.py` do fork `work/ptbr-compat`. Solicitar somente as contagens agregadas (`input_rows`, `matched_rows`, `mapped`, `unmapped`, `ambiguous`, conflitos e ignoradas) e eventuais erros; nunca receber os relatórios JSON, que contêm textos extraídos.
- Nenhum adaptador foi executado ainda. Ainda faltam CSVs-base da mesma build Zohar, codec `txcodec.py` real, `zmod diff`, `zmod check`, pacote PT-BR e teste funcional no jogo. A estimativa de conclusão do Episode I não deve subir apenas pelo número de linhas extraídas: este é o primeiro dado real necessário para validar a ponte, não a tradução em si.
- Nenhuma ISO, JSON, string extraída ou asset foi enviado ao GitHub. Nenhum arquivo do jogo foi modificado. Esta atualização registra o resultado e não tem CI de código associado.

### 22/12/2026 — primeiro bridge real das seis famílias: 1.282 linhas mapeadas

- O usuário executou os seis relatórios com o dump local de 8.660 linhas. Resultado impresso pelo bridge: MAIN 382 mapped / 2 unresolved / 1 key conflict; OV01 799 / 24 / 3; OV02 5 / 0 / 0; OV10 2 / 0 / 0; OV11 8 / 0 / 0; OV12 86 / 0 / 0.
- Total agregado: **1.282 associações mapeadas**, de 1.308 linhas consideradas. Restam 26 linhas retiradas: 18 ambiguidades no OV01 e oito linhas de conflito (duas no MAIN e seis no OV01), correspondentes a quatro chaves conflitantes no total (uma MAIN, três OV01). O relatório não encontrou status `unmapped` nesses seis resultados. O contador `key_conflicts` é número de chaves conflitantes, não número de linhas removidas.
- Correção importante da leitura do comando PowerShell executado: a coluna `Unmapped=0` estava correta, mas a coluna não somava status `conflict`; portanto o resumo visual escondia as oito linhas conflitantes. Para futuros resumos, separar explicitamente `unmapped`, `ambiguous` e `conflict`.
- Distribuição por família é desigual e precisa ser investigada antes de importar: MAIN 382; OV01 799; OV02 somente 5; OV10 somente 2; OV11 somente 8; OV12 86. Os totais estáticos de chaves/famílias documentados no código (por exemplo, 45 células OV02, 11 endereços OV10, 69 OV11) não garantem que todas apareçam no dump local. Em particular, baixa correspondência OV02/OV10/OV11 deve ser auditada por owner, método e status antes de interpretar como cobertura real ou como falta de tradução.
- Os 1.282 são associações da string extraída à chave Zohar e não contagem de textos efetivamente importáveis: ainda faltam CSVs-base da mesma distribuição, validação de chave contra esses CSVs, revisão de `hide/lock`, deduplicação/confirmação de bytes pelo adaptador com o `txcodec.py` real, revisão de warnings, `zmod diff` e `zmod check`. Não somar as linhas de entrada (8.660 repetidas em cada relatório) como seis conjuntos independentes.
- Relatórios locais: `%TEMP%\x1-bridge-reports-535e6c93040c4b57905f19cfd95c7e88\`. Continuam proibidos upload/commit/compartilhamento dos JSONs ou de strings extraídas.
- Próximo passo: uma auditoria local agregada, sem mostrar os textos, com distribuição por `owner_table`, `mapping_method`, `font`, `hide/lock` e status real; simultaneamente tentar recuperar do histórico do PowerShell o caminho de `zmod.exe` usado na execução de diagnóstico anterior. Com o executável identificado, extrair os CSVs-base limpos no diretório temporário e só então executar o adaptador.
- Nenhuma ISO ou arquivo do jogo foi alterado. Esta etapa é de validação de dados local e documentação; sem CI de código associada.

### 22/12/2026 — auditoria de flags/owners e identificação do zmod.exe

- A auditoria local dos seis relatórios confirmou zero chaves duplicadas dentro de cada família. Flags encontradas: MAIN 85 hidden / 50 locked; OV01 37 hidden / 16 locked; OV02 0 / 0; OV10 1 / 0; OV11 0 / 0; OV12 74 / 66. Hidden e locked podem se sobrepor; não subtrair separadamente sem calcular a união. O adaptador recusa por padrão qualquer linha com qualquer uma das duas flags e também recusa warnings do codec.
- Entradas por família: MAIN 382 chaves únicas; OV01 799; OV02 5; OV10 2; OV11 8; OV12 86. MAIN tem dois conflitos; OV01 tem 18 ambiguidades (1 owner truncado, 9 compartilhamentos com accNameTbl, 2 com ma, 1 com engNameTbl+frmNameTbl, 2 com frmNameTbl+playerNameTbl, 3 com frmNameTbl) e seis linhas em três chaves conflitantes. Sem status `unmapped` nessa execução.
- Distribuição de mapeamentos pequenos: OV02 = 5 em `ListText`; OV10 = 1 em `CardListDisp` (hidden) e 1 em `NewCMPGameModeExit`; OV11 = 4 com owner `(none)`, 2 `coin_main`, 2 `PokerMain`; OV12 inclui 41 em `s_aWepTbl.0`, todos mapeados pelo método `elf-address`, com 39 hidden e 38 locked. O bridge estrutural OV11 espera o owner `x1_ViewerText`; OV12 espera `s_aWepPicTbl_0` e `s_aWepTbl_0`. O owner visto `s_aWepTbl.0` difere do identificador de fonte por pontuação, levantando uma hipótese verificável de alias ELF/símbolo. Ainda não corrigir o código nem promover aliases até comparar a lista integral de owners do dump bruto, sem texto.
- OV10 apresenta somente dois dos 11 endereços estáticos no dump. A cobertura local precisa comparar o conjunto exato de endereços esperados com os IDs efetivamente extraídos. Não assumir que endereços ausentes são strings importáveis nem que isso seja uma lacuna da tradução; podem não ser referenciados/extraídos ou divergir no executável modificado.
- O usuário recuperou o executável oficial de ferramentas que utilizou no diagnóstico anterior: `C:\Users\Yago\Desktop\Demais pastas\zohar-0.4.1-windows-x86_64\zohar-0.4.1-windows-x86_64\zmod.exe`. O diagnóstico anterior foi executado sem `-DataRoot`, portanto a próxima extração-base deve usar o mesmo comportamento/configuração padrão, sem passar `--data-dir`, para que os CSVs correspondam ao conjunto de dados já inspecionado.
- Próxima etapa imediata: probe local do dump bruto que imprima apenas owners/contagens e compare os endereços estáticos esperados com endereços presentes; em paralelo, exportar `text/**` com esse `zmod.exe` para uma pasta nova em `%TEMP%` e contar as linhas dos seis CSVs-base. Depois disso revisar/ajustar aliases com testes, regenerar relatórios e só então executar o adapter sem flags de opt-in.
- Não foi criado CSV traduzido ainda. Não executar `--include-flagged` ou `--allow-warnings` em lote. Nenhum dado local foi enviado ao GitHub.

### 22/12/2026 — auditoria de owners/endereço e CSVs-base reais extraídos

- O usuário executou o probe agregado do dump real. Owners estruturais de OV02:
  - Fonte espera `moji00_0`, dump tem `moji00.0` (3 linhas); espera `moji01_1`, dump tem `moji01.1` (3); espera `mes_7`, dump tem `mes.7` (2); espera `text_3`, dump tem `text.3` (5); espera `text2_4`, dump tem `text2.4` (3). `ListText` casa exatamente (5 linhas de sete slots registrados). Os quatro owners derivados com sufixo de endereço `msg00_...` precisam de correspondência por endereço/estrutura, não de alias textual simples. `idx_7` e `idx_kana` não têm owner candidato reconhecível no top do dump.
  - OV12: os owners estruturais esperados são `s_aWepPicTbl_0` (36 ponteiros reais em 288 slots) e `s_aWepTbl_0` (41 ponteiros em 82 slots). O dump registra `s_aWepPicTbl.0` (36) e `s_aWepTbl.0` (41). A equivalência é plausível por normalização do separador `.` versus `_`, mas requer alias unívoco e teste de ausência de colisões antes da alteração. Os 41 registros `s_aWepTbl.0` estão no relatório atual apenas pelo mapa ELF; 39 escondidos e 38 bloqueados. O alias correto pode acrescentar a verificação estrutural, não deve remover flags.
  - OV11 não mostrou owner exato `x1_ViewerText`; o probe imprimiu apenas os 25 maiores owners e não conclui ausência da tabela. Requer listar todos os 35 owners e investigar os símbolos de viewer sem pressupor alias.
- Endereços estáticos candidatos/presentes no dump: MAIN 547/384; OV10 11/2 (nove ausentes); OV11 9/8 (um ausente); OV12 87/86 (um ausente). Endereço ausente não é automaticamente texto não traduzido: pode não ter referência que o extractor exporte, ou divergir da imagem patchada. Presença exata não substitui revisão de flags/codec.
- O usuário identificou `zmod.exe` no pacote local `zohar-0.4.1-windows-x86_64`, e exportou os seis CSVs-base com configuração padrão (sem `--data-dir`). As contagens batem exatamente com o diagnóstico anterior: `menus.csv` 685 linhas (72.168 bytes), `battle.csv` 1.254 (145.430), `title-and-terminal.csv` 104 (17.221), `card-game.csv` 416 (86.436), `casino.csv` 69 (16.618), `agws-game.csv` 123 (11.621). Base local: `%TEMP%\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\text\`.
- A identidade por número de linhas confirma que a mesma distribuição/tabelas do diagnóstico anterior está sendo utilizada. Nenhum CSV traduzido ainda foi gerado; o próximo marco é executar o adaptador local com `txcodec.py` verdadeiro, sem `--include-flagged` nem `--allow-warnings`, para medir codificação efetiva e recusas por IDs/flags/codec. Os CSVs que ele gerar serão somente drafts locais até `zmod diff` e `zmod check`.
- Nenhuma mudança foi feita no bridge com base apenas na hipótese de separadores. Nenhum dado/JSON/asset/ISO local foi enviado ou alterado.

### 22/12/2026 — adaptador executado com txcodec.py real (sem opt-ins)

- O usuário executou `x1_text_import_adapter.py` com o `txcodec.py` do extractor oficial, CSVs-base recém-extraídos da distribuição Zohar local e relatórios bridge das seis famílias. Não passou `--include-flagged` nem `--allow-warnings`.
- Resultado real do codec:
  - MAIN `menus.csv`: 382 mapeamentos, 297 codificados, 85 recusados (`hidden_or_locked`), 0 warnings.
  - OV01 `battle.csv`: 799 mapeamentos, 761 codificados, 38 recusados (37 `hidden_or_locked`, 1 `codec_warning`), 0 warnings aceitos.
  - OV02 `title-and-terminal.csv`: 5/5 codificados, nenhuma recusa.
  - OV10 `card-game.csv`: 2 mapeamentos, 1 codificado, 1 recusado (`hidden_or_locked`).
  - OV11 `casino.csv`: 8/8 codificados.
  - OV12 `agws-game.csv`: 86 mapeamentos, 12 codificados, 74 recusados (`hidden_or_locked`).
- Total: **1.084 chaves únicas codificadas**, 198 recusas, nenhum warning aceito. O 1 warning do OV01 é uma recusa por segurança, não uma falha global do codec. Os CSVs produzidos são cópias completas da base com apenas os textos mapeados substituídos por tags hexadecimais; ainda não foram comparados nem validados pelo Zohar. Pastas locais: draft `%TEMP%\x1-ptbr-mod-draft-8536778a3de3469d8c7ace698492e339\`; relatórios `%TEMP%\x1-adapter-audit-7822f94f43574ee2b000be1f5f040049\`.
- Nenhuma flag de inclusão foi usada. Não promover as linhas hidden/locked nem aceitar o warning automaticamente. Especialmente no OV12, somente 12 de 86 ficaram no draft com os filtros atuais.
- Próximo passo: usar `zmod diff --game x1 <draft-root> <mod-folder>` para materializar apenas os rows que realmente diferem do jogo e criar manifest local, depois executar `zmod check --game x1 <mod-folder>`. A referência de comportamento/CLI é `tools/zmod/zmod_tool.cpp` upstream: diff recebe dois caminhos posicionais (árvore editada e pasta mod); check recebe a pasta mod. Só depois de `check` avaliar IDs, placeholders, glyphs, encoding e limites de célula poderemos decidir se o draft pode ser mantido. Ainda não criar ZPK nem instalar.
- Os oito CSVs? Não: exatamente seis CSVs (menus, battle, title-and-terminal, card-game, casino, agws-game) foram gerados. A base original permanece intacta. Nenhum arquivo local foi enviado ao GitHub.


### 22/12/2026 — primeira validação real do mod de seis tabelas

- O draft gerado com o `txcodec.py` real foi comparado com a base de `zmod extract` e validado localmente com o `zmod.exe` do pacote 0.4.1. A validação inicial encontrou um único erro em `text/battle.csv`, chave `eth_name_increases_rare_item_acquisition_rate10_format2`: a frase PT-BR continha `10% a`, que foi interpretada pelo verificador como a conversão `%a`, embora a tabela não passe argumento algum.
- A tradução dessa única chave foi ajustada de “Aumenta em 10% a chance de obter itens raros” para “Aumenta em 10 por cento a chance de obter itens raros”. O adaptador foi executado novamente: OV01 codificou 761 linhas, manteve 38 recusas e aceitou zero warnings. Uma comparação completa do CSV confirmou que somente a chave indicada mudou; contexto, original, IDs e demais linhas permaneceram iguais.
- Dois arquivos de backup que haviam sido colocados acidentalmente dentro de `text/` foram movidos para `%TEMP%\\x1-ptbr-preserved-backups\\`. O draft final voltou a conter exatamente seis CSVs.
- Resultado final de `zmod diff`: 6/6 arquivos comparados e 6 tabelas de texto alteradas (297 menus, 761 battle, 5 title-and-terminal, 1 card-game, 8 casino, 12 agws-game). `zmod check`: **0 erros e 0 conflitos**, com seis text files, zero arquivos fora do layout, zero membros/imagens/outras formas e zero tabelas de dados. Mod temporário validado em `%TEMP%\\x1-ptbr-bridge-review-final-5ac5f17152e4491c82a27bac6ccb758c\\`.
- As contagens totais do adaptador continuam: **1.084 chaves codificadas e 198 recusas**, sem warnings aceitos. As recusas são 197 linhas hidden/locked e uma linha com warning de codec; nenhuma flag `--include-flagged` ou `--allow-warnings` foi usada. Essas linhas continuam fora do mod até revisão individual.
- Esse marco comprova que as seis tabelas atuais são importáveis e que as 1.084 alterações codificadas passam pelo verificador do Zohar 0.4.1. **Não comprova cobertura completa de textos do Episode I**, nem valida fontes/glyphs, assets/texturas, cenas/scripts ou exibição durante o jogo. Nenhum ZPK foi criado ou instalado; ISO, dados de jogo e relatórios extraídos permaneceram locais.

### 22/12/2026 — conferência upstream da release 0.4.2

- O upstream publicou a release **0.4.2** em 22/12/2026, no commit `b9614546a4ea3404fe13d57d6652da23225e16a6`, sete commits após a base anterior `edad942ec37448c0740d9e282a8aaea24f88583e`.
- A correção diretamente relevante ao Episode I é a ordem de desenho das sombras/contornos de fontes HD sob `ZR_BLEND_DEST_ALPHA`, usada nas janelas de diálogo: a face é desenhada antes da sombra e a escrita de alpha é preservada durante a passagem da sombra.
- Essa implementação já está presente no branch `work/ptbr-compat`: `games/x1/src/main/xgl_font.c` é idêntico ao upstream 0.4.2; `tests/test_x1_font_hd_shadow.c` também é idêntico, e o alvo correspondente está registrado em `tests/CMakeLists.txt`. Portanto, não foi necessário duplicar/portar esse patch.
- A release 0.4.2 também contém alterações gerais de overlay/controles, processamento de FMV e correções específicas de X2/X3. Elas foram avaliadas separadamente; não foram copiadas indiscriminadamente nesta etapa. O upstream e a branch `main` do fork não foram alterados.
- A validação local do mod continua feita pelo `zmod.exe` 0.4.1 existente no PC; a conferência do código do branch considerou a implementação e o teste de X1 do upstream 0.4.2. Nenhuma CI nova foi declarada por esta validação local.

### Próxima ordem de trabalho após a primeira aprovação do zmod

1. Inspecionar a recusa única de codec do OV01 e classificar as 197 linhas hidden/locked por tabela e motivo, sem ativar opt-ins em massa.
2. Fechar as lacunas de mapeamento/owners das overlays e revisar a cobertura real das tabelas de programa.
3. Avançar para cenas/scripts, tabelas binárias, fontes/glyphs e assets gráficos traduzidos.
4. Só depois de cobertura suficiente e revisão das recusas criar um ZPK local, testar a montagem e validar sistemas reais do Episode I em execução.


### 22/12/2026 — segunda validação real; duas recusas de codec resolvidas

- A inspeção da única recusa de codec OV01 identificou a chave `eth_name_domo_text`, ID de origem `ovl:OV01.OVL:a4d5e0`, fonte `battle`. O texto original era `DOMO-β`; o `txcodec.py` advertia que `β` não desenha na grade da fonte de batalha.
- A substituição foi limitada a essa única chave: `DOMO-β` → `DOMO-Beta`. O adaptador com o codec real codificou 762 linhas OV01, manteve 37 recusas hidden/locked e aceitou zero warnings. Comparação integral dos CSVs confirmou que somente `eth_name_domo_text` mudou.
- O draft atualizado passou novamente por `zmod diff`: exatamente seis CSVs/tabelas de texto. `zmod check`: **0 erros e 0 conflitos**; `battle.csv` agora contém 762 linhas alteradas.
- Totais atualizados das seis famílias: **1.085 chaves codificadas**, **197 recusas hidden/locked**, zero warnings aceitos. Nenhum `--include-flagged` ou `--allow-warnings` foi usado. As 197 recusas continuam excluídas para auditoria individual.
- Mod temporário validado: `%TEMP%\\x1-ptbr-bridge-review-beta-c85a7b3454344731ada91926e6301a36\\`. Backups do relatório e do CSV de batalha ficam em `%TEMP%\\x1-ptbr-preserved-backups\\`. Os dados privados do disco, ISO e relatórios continuam locais.
- Esse resultado conclui a primeira verificação estrutural e de compatibilidade de placeholders/glifos para os 1.085 registros nas seis tabelas de programa mapeadas. Não equivale à conclusão da tradução completa: cenas/scripts (9.615 textos em 483 tabelas de cena, além de system), tabelas binárias, outros textos de executáveis, cobertura integral das tabelas, fonts/glyph patches, imagens/texturas e prova dentro do jogo permanecem pendentes. Nenhum ZPK foi criado/instalado.

### Próximo bloco — auditoria segura das 197 recusas hidden/locked

1. Gerar um resumo agregado por família, valor de `hide`, valor de `lock` e motivo, sem imprimir nem exportar os textos de origem.
2. Distinguir flags que decorrem de metadados da extração de casos que exigem comprovação de célula/endereço/uso antes de qualquer inclusão. Não usar flags em massa.
3. Revisar primeiro grupos com correspondência estrutural inequívoca e sem colisões; manter todos os demais excluídos.


### 22/12/2026 — interpretação das flags do extrator e auditoria de recusas

O relatório local confirmou 197 recusas com flags, distribuídas em 65 linhas somente `hide` e 132 linhas com `hide+lock`; não há `lock` isolado.

A semântica foi conferida na implementação pública `txfam_ovl.py` do Xenosaga I Python Extractor, commit `6ca3cfb008745a43b29f96dc8a7a4dceaa21d5e5`:
- `hide` classifica uma linha como não pertencente ao texto normal do jogador e a oculta do editor de tradução; por si só, não é a barreira estrutural que impede uma escrita.
- `lock` é a barreira de escrita do próprio extrator. A validação do extrator recusa uma alteração quando `row["lock"]` está definido.
- O nosso adaptador é intencionalmente mais conservador: recusa tanto `hide` quanto `lock`. Não alteramos flags nem ativamos `--include-flagged`.

Composição atual das 65 linhas somente `hide`: 18 debug/format strings, 24 rótulos japoneses de ferramentas do desenvolvedor e 23 fragmentos classificados como não word-like. Por família:
- MAIN: 5 debug, 9 japonês, 21 não word-like.
- OV01: 10 debug, 11 japonês.
- OV10: 1 japonês.
- OV12: 3 debug, 3 japonês, 2 não word-like.

As 132 linhas com `hide+lock` são: 54 caminhos/nome de arquivo carregado pelo jogo, 77 identificadores internos e um pointer word que apenas parece texto. Nenhuma foi aprovada para tradução. O extrator também possui uma regra de lock para strings cujos bytes são compartilhados/endereço interno; ela não apareceu entre estas 197 linhas.

Conclusão provisória: as 197 recusas não devem ser contabilizadas como 197 linhas de diálogo ou interface PT-BR faltantes. Pelos motivos registrados, elas são classificadas como conteúdo de desenvolvedor, fragmentos ou dados internos. A decisão continua conservadora; nenhuma flag foi removida e nenhuma dessas linhas entrou no draft. Próximo: auditoria de cobertura das chaves visíveis e dos mapeamentos que ainda não foram correlacionados, não desbloqueio em massa.


### 22/12/2026 — aliases explícitos para grupos OV02/OV12 (em validação CI)

A revisão do dump real mostrou:
- OV02: além dos cinco registros `ListText` já mapeados, há arrays com índices compatíveis com as declarações registradas do fork: `moji00.0` (3 slots presentes em uma tabela de 4), `moji01.1` (3 slots presentes em 4), `mes.7` (2 em 3), `text2.2` (3 em 3) e `text2.4` (3 em 4). Os grupos `msg00.0`, `msg00.1` e `text.3` continuam sem alias porque colidem com múltiplas variáveis/estruturas no código ou têm índices repetidos; não foram mapeados.
- OV12: `s_aWepTbl.0` tem 41 linhas nos offsets `0, 2, ..., 80`; o alias serve para exigir que os índices registrados concordem com o mapa de endereços ELF independente. A estrutura `s_aWepPicTbl.0` também tem 36 ponteiros em offsets `0, 8, ..., 280`, mas o call site em `rg_disp.c` usa esses valores somente como identificadores de busca de imagens via `strcasecmp`. Eles não são texto visível e ficam deliberadamente fora da allow-list de aliases.
- O bridge aplica uma allow-list explícita de aliases de pontuação (OV02: `moji00.0`, `moji01.1`, `mes.7`, `text2.2`, `text2.4`; OV12: somente `s_aWepTbl.0` para validação cruzada). Ele mantém o nome bruto do grupo e registra separadamente o proprietário C canônico. Não há normalização genérica de nomes.
- Foram adicionados testes para os aliases OV02, para garantir que IDs de lookup de imagens OV12 não sejam promovidos a texto traduzível, e para exigir concordância entre índice/ponteiro e endereço ELF no OV12.
- Antes de usar novos mapeamentos no draft, aguardar CI e regenerar somente os relatórios locais OV02/OV12; depois passar pelo adaptador real e comparar o CSV candidato. Não usar opt-ins de flags ou warnings, não criar/instalar ZPK.


### Refinement after inspecting OV12 call sites (22 December 2026)

The `s_aWepPicTbl.0` layout is structurally understood, but its strings are weapon-picture lookup identifiers compared with `strcasecmp` in `rg_disp.c`. They are not player-facing text. The alias was therefore removed from the bridge allow-list and a regression test now asserts that these rows remain ignored. Only `s_aWepTbl.0` remains as an additional pointer-index cross-check against its existing ELF-address mapping; the adapter continues to enforce every hide/lock flag.


### 22/12/2026 — testes de regressão dos aliases aprovados no CI

O workflow `ci`, execução [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269), confirmou sucesso nas etapas:
- `Test X1 overlay-to-table mapping` — sucesso.
- `Test X1 font-aware import adapter` — sucesso.
- `Check the PowerShell 5.1 diagnostic script` — sucesso.
- `Install tools (Windows)` — sucesso.

No momento deste registro, o job `windows-x86_64` continua executando etapas posteriores de build/testes do projeto; não registrar o workflow inteiro como verde até o término.

## CURRENT CONTINUATION CHECKPOINT — 22 December 2026

This is the newest handoff point for the next ChatGPT conversation. Read this section first, then follow the earlier project rules and technical history above.

### Repository and protection boundaries
- Fork: mYagoSec/project-zohar-ptbr; active branch: work/ptbr-compat.
- Branch HEAD when this checkpoint was prepared: 3a739a37b3bc063c489e2cb7cde743c98f958f30 (documentation-only commit). Latest code/test change: 18ff0215c9126b2da7b1eb22a906986e0de75ea8.
- Fork main and upstream OpokXeno/project-zohar remain untouched. Do not merge/rebase/push to them, create releases, or modify local game data/ISO.
- Current branch comparison at checkpoint: 183 commits ahead, zero behind of fork main.

### Confirmed work already complete
1. Six program tables have a locally validated draft: 1,085 unique text keys encoded; 197 flagged rows still refused; zero codec warnings accepted. The last successful local zmod diff/check had 0 errors and 0 conflicts. No ZPK has been created or installed.
2. The single codec warning eth_name_domo_text was resolved locally from DOMO-β to DOMO-Beta. Only this one battle.csv ID changed in that correction. Local draft and backups are on the user's PC; do not ask the user to upload extracted strings or ISO.
3. The 197 flag refusals were classified: 65 hide only (18 debug/format, 24 Japanese developer labels, 23 not-word-like fragments) and 132 hide+lock (54 paths, 77 identifiers, one pointer word). None was admitted; no flags or opt-in switches were used.
4. The new bridge alias allow-list and regression tests were committed:
   - OV02: moji00.0 -> moji00_0, moji01.1 -> moji01_1, mes.7 -> mes_7, text2.2 -> text2_2, text2.4 -> text2_4.
   - OV12: only s_aWepTbl.0 -> s_aWepTbl_0, with pointer-index and independent ELF-address agreement required.
   - Do NOT alias s_aWepPicTbl.0: although its 36 pointer slots and stride are proven, rg_disp.c uses those strings as image lookup identifiers in strcasecmp, not player-facing text. A regression test ensures they remain ignored.
   - OV02 msg00.0, msg00.1 and text.3 remain unmapped because their C owner/record relationships are not unambiguous.
5. The test code includes regressions for these aliases, the OV12 address/pointer cross-check and exclusion of non-text image IDs. GitHub CI successfully completed the X1 bridge tests, X1 font-aware adapter tests, PowerShell 5.1 syntax validation and Windows tool installation.

### CI status at this checkpoint
- Workflow run 51048506269 tests code commit 18ff0215c9126b2da7b1eb22a906986e0de75ea8.
- It was still in progress when checked; active job windows-x86_64, current step Build. No failed steps observed. Do not claim the full workflow is green until the run's final conclusion is success.
- A later documentation-only commit (this handoff checkpoint) does not alter the tested source code.

### Immediate next action — user has NOT run the new local bridge refresh script yet
The most recent assistant response supplied a complete PowerShell 5.1 script. It downloads the exact bridge from code commit 18ff0215c9126b2da7b1eb22a906986e0de75ea8, backs up the existing local x1_ovl_table_bridge.py under %TEMP%\x1-ptbr-preserved-backups\, then runs only local OV02/OV12 report generation. The script asserts:
- OV02: exactly 19 mappings (5 previously mapped ListText + 14 new entries from five aliases), zero unresolved and zero conflicts.
- OV12: 86 mappings, zero unresolved/conflicts; 41 s_aWepTbl.0 rows must have method elf-address+pointer-index; s_aWepPicTbl.0 must remain absent from mappings.
- The new report directory is printed as %TEMP%\x1-bridge-alias-review-<guid>\; reports are x1-ov02-map.json and x1-ov12-map.json.
- Script changes only the local bridge file and creates local JSON reports/backups. It does not change translation CSVs, extracted data, ISO, flags or ZPK.
- Wait for the user's console output before supplying another command. Do not ask them to repeat already-known paths.

### What to do after the local report script succeeds
1. Inspect generated OV02 mapping entries by key/index only (avoid printing source strings); verify the 14 expected keys are the cells registered in the C source. Check duplicate zohar_key values and source-row hide/lock flags (the adapter must still refuse flags).
2. Run x1_text_import_adapter.py on the new OV02 and OV12 reports against the original base CSVs, each into a separate candidate directory. Do not write directly over the draft.
3. Verify adapter outcomes and compare candidate CSVs with the existing draft: only new unique IDs may change, no context/original values may change, no conflicts, no warnings, no hidden/locked lines admitted. Keep backups outside text/.
4. If candidate diffs are strictly expected, promote the two CSVs with backups and run clean zmod diff plus zmod check. Preserve the intended six-table structure except for whichever tables are actually affected; do not assume family count equals changed-table count.
5. Update this handoff and diagnostics after the milestone, then resume remaining visible text coverage and the rest of Episode I scope: scene/script text, binary data tables, remaining executable text, fonts/glyphs, graphic assets, then in-game validation. No ZPK until sufficiently broad coverage and review are complete.

### Known local paths (do not ask user to repeat)
- Retail ISO: C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso
- Local fork checkout: C:\Users\Yago\project-zohar-ptbr
- Zohar 0.4.1 zmod: C:\Users\Yago\Desktop\Demais pastas\zohar-0.4.1-windows-x86_64\zohar-0.4.1-windows-x86_64\zmod.exe
- Extractor checkout: C:\Users\Yago\Xenosaga1PythonExtractor
- Original local dump: %TEMP%\x1-ovl-rows-0407b0579e474735bf32ef87d4da0f90.json
- Original bridge reports: %TEMP%\x1-bridge-reports-535e6c93040c4b57905f19cfd95c7e88\
- Existing local draft: %TEMP%\x1-ptbr-mod-draft-8536778a3de3469d8c7ace698492e339\
- Preserved backups: %TEMP%\x1-ptbr-preserved-backups\
- Original base CSV root: %TEMP%\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\text\
- Latest local OV01 adapter report for the resolved beta fix: %TEMP%\x1-ov01-beta-adapter-8b3a4ffb073d4bdeb2b5ae7525618321.json.
- Adapter code: tools/translation/x1_text_import_adapter.py; bridge code: tools/translation/x1_ovl_table_bridge.py.

Never include local extracted source strings, ISO data or private reports in GitHub commits. The handoff preserves paths, hashes, counts, validation results and decisions, not user-local source contents.
### 22/12/2026 — relatórios OV02/OV12 regenerados com os aliases testados

O usuário executou com sucesso o script local de atualização do bridge (código exato do commit 18ff0215c9126b2da7b1eb22a906986e0de75ea8). Backup do bridge anterior: `%TEMP%\x1-ptbr-preserved-backups\x1-ovl-table-bridge-before-alias-20261222-084901.py`.

Resultados reais dos relatórios novos em `%TEMP%\x1-bridge-alias-review-09507bd959b843c4a5f0fa879c97e3f7\`:
- OV02: 19 mapeados, 0 unresolved, 0 conflitos de chave (14 mappings novos em relação ao antigo relatório de cinco).
- OV12: 86 mapeados, 0 unresolved, 0 conflitos; 41 registros `s_aWepTbl.0` validados com método `elf-address+pointer-index`.
- `s_aWepPicTbl.0` ausente das mappings, corretamente excluído como IDs de lookup de imagens.
- CSV de tradução não alterado; nenhum ZPK criado/instalado.

### Próximo passo imediato

Executar o adaptador `x1_text_import_adapter.py` para os dois relatórios novos, usando base CSVs originais e saída candidata separada. Verificar os 14 registros OV02 novos, os 41 nomes de armas OV12 continuam sujeitos a `hide/lock` e devem ser recusados pelo adaptador quando marcados; nenhum opt-in. Comparar os candidatos com o draft existente, preservando as cinco entradas antigas de `title-and-terminal.csv` e as entradas anteriores de `agws-game.csv`. Não substituir o draft até as diferenças e flags estarem auditadas. Caminhos exatos estão no checkpoint acima e no resultado do usuário.

## CHECKPOINT CORRECTION — user generated the new local bridge reports (22 December 2026)

This section supersedes the earlier pending-report instruction above. The report-generation script has now been run successfully.

- Local bridge backup: `%TEMP%\\x1-ptbr-preserved-backups\\x1-ovl-table-bridge-before-alias-20261222-084901.py`.
- New report directory: `%TEMP%\\x1-bridge-alias-review-09507bd959b843c4a5f0fa879c97e3f7\\`.
- OV02 report: 19 mapped, 0 unresolved, 0 conflicts.
- OV12 report: 86 mapped, 0 unresolved, 0 conflicts; all 41 `s_aWepTbl.0` records use `elf-address+pointer-index`; `s_aWepPicTbl.0` is excluded.
- No CSV was changed; no ZPK created/installed.
- Immediate next action: run the real adapter on the new OV02/OV12 reports into separate CSV candidates using original base CSVs and `txcodec.py`, with no `--include-flagged` or `--allow-warnings`. Review hide/lock refusals, warnings, unique keys, and diffs against existing draft before promoting any candidate.
- The branch comparison at this checkpoint is 185 ahead and 0 behind of fork `main`; `main` and upstream remain untouched.
- CI run [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269) was `in_progress` when last checked; do not claim success until its final conclusion is success.

### Adapter alias results and CI completion (22 December 2026)

The user ran the font-aware adapter on the regenerated reports into a separate temporary candidate tree:
- OV02: 19 bridge mappings; 17 encoded; 2 refused; 0 codec warnings; 2 refusals are hidden/locked; 0 other refusals. Existing draft had 5 changed entries; 12 genuinely new entries were added in the candidate.
- OV12: 86 bridge mappings; 12 encoded; 74 refused; 0 codec warnings; all 74 refusals are hidden/locked; 0 other refusals. The 12 encoded entries were already present in the draft, so no new translation was added.
- In total, this alias batch adds 12 new translation rows to the separate merged candidate. The existing draft was not overwritten.
- Candidate CSVs were created and merged into `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\merged-draft\\`.
- `zmod diff` invocation then surfaced a PowerShell 5.1 `NativeCommandError` at the native process call while `$ErrorActionPreference = 'Stop'`. The script stopped before capturing `$LASTEXITCODE`, and `zmod check` did not run. Do not label this as a confirmed zmod failure or a pass; isolate native stdout/stderr and capture the process exit code, then run diff/check.
- The adapter stage itself had no unflagged refusals and no codec warnings. The original draft is intact; no ZPK was created/installed.

CI workflow run [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269) has now completed successfully. The X1 bridge tests, font-aware adapter tests, PowerShell 5.1 syntax validation, Windows tool installation, Windows build, synthetic disc converter tests and release archive completed with success; no failed steps.


### ZMOD validation completed for the OV02/OV12 alias batch (22 December 2026)

The user reran validation with PowerShell native-command error handling corrected. Results from the separate candidate at `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\`:

- `zmod diff`: exit 0. Compared the consolidated candidate tree against the X1 layout; generated six text-table files, zero whole files, zero members, zero pictures, zero other forms, zero data tables. The six table counts were: `agws-game.csv` 12 rows; `battle.csv` 762; `card-game.csv` 1; `casino.csv` 8; `menus.csv` 297; `title-and-terminal.csv` 17.
- `zmod check`: exit 0; 0 errors and 0 conflicts with 0 active mods. It recognized six text files and no unexpected forms.
- The first line `System.Management.Automation.RemoteException` was emitted by PowerShell's native stderr capture; the actual zmod process exit code was 0 and the command completed successfully.
- The 12 new OV02 translations are incorporated in the candidate `title-and-terminal.csv`; the 12 encoded OV12 entries were already present in the previous draft. No previous tables were lost.
- Candidate folder: `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\merged-draft\\`.
- Generated validation mod folder: `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\zmod-validation\\`.
- The pre-existing draft `%TEMP%\\x1-ptbr-mod-draft-8536778a3de3469d8c7ace698492e339\\` was not overwritten. No ZPK was created or installed.

This closes the executable-table alias recovery/adapter/structural validation batch. It does not establish complete Episode I translation coverage or in-game correctness. Continue with systematic discovery and coverage of remaining player-visible text, data tables, scene/script content, fonts/glyphs, images/textures and eventual runtime validation.

# LATEST CONTINUATION CHECKPOINT — 22 December 2026 (after OV02/OV12 ZMOD validation)

This is the current continuation point. It supersedes every earlier section that says the bridge reports, adapter, or ZMOD validation are still pending.

## Repository and branch
- Repository: `mYagoSec/project-zohar-ptbr`; branch: `work/ptbr-compat`.
- HEAD before this checkpoint: `19a6b320d24f23d3722c503bf473de806d4cf78c`.
- Branch comparison at this checkpoint: 188 ahead / 0 behind of fork `main`.
- Fork `main` and upstream `OpokXeno/project-zohar` remain untouched. No merge, rebase, force-push, release or ZPK install.

## Closed milestone: six executable text tables
- The real local ISO dump produced 8,660 source rows. The bridge uses exact address/structure matches and explicit, tested owner aliases only.
- The latest local OV02 report has 19 mappings, zero unresolved, zero key conflicts. The 14 new alias mappings expanded the mapped portion beyond the prior five ListText entries.
- The latest local OV12 report has 86 mappings, zero unresolved, zero conflicts. Forty-one `s_aWepTbl.0` entries were cross-checked by ELF address and pointer index; `s_aWepPicTbl.0` remains excluded as image lookup IDs.
- Adapter results for the new aliases: OV02 17 encoded, 2 hidden/locked refused, 0 other refusals, 0 codec warnings; OV12 12 encoded, 74 hidden/locked refused, 0 other refusals, 0 codec warnings. The 12 OV12 translations were already in the draft; OV02 adds 12 genuinely new rows to the consolidated candidate.
- Previous six-table candidate state: after the alias batch, the consolidated tree still contains six text CSVs: menus 297, battle 762, title-and-terminal 17, card-game 1, casino 8, agws-game 12.
- `zmod diff` returned exit 0 and generated exactly six text-table overrides; `zmod check` returned exit 0 with 0 errors and 0 conflicts. The PowerShell RemoteException line was stderr capture noise, not a zmod failure.
- Consolidated candidate: `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\merged-draft\\`.
- ZMOD validation folder: `%TEMP%\\x1-adapter-alias-review-4bbbb9acb46f4d809d185ff0d60a42e1\\zmod-validation\\`.
- Original draft `%TEMP%\\x1-ptbr-mod-draft-8536778a3de3469d8c7ace698492e339\\` remains untouched. No ZPK has been packed or installed.

## CI
- Workflow run [51048506269](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51048506269) completed with success: bridge tests, adapter tests, PowerShell syntax check, Windows tools, Build, synthetic disc converter tests and release archive all passed. This is build/test coverage, not in-game verification.

## What is already translated on the user's converted game data
The earlier local diagnostic (21 December) found 483 scene CSVs / 9,610 rows, of which 2,796 rows triggered Portuguese heuristics; data tables: 36 CSVs / 4,898 records, of which 375 triggered Portuguese heuristics. These are candidate indicators only, not a translation percentage or exact proof. The diagnostic extraction was temporary and its files were not preserved in that run.
- The local data-table export differed from the source documentation's expected total mainly at `field/event-items.csv`: 72 local rows versus 255 documented; the difference of 183 remains unexplained. Do not treat it as a confirmed missing translation until the actual file size/content and table parsing are inspected.
- The report found zero Portuguese heuristic signals in native program text tables, which is consistent with the port sourcing these from its own `x1.project.zpk` instead of executing the PS2 ELF. That is why the executable bridge work was required.
- Scene/script and data files are read from the converted game data; they may already carry the source patch's translation. The next step is an evidence-based local audit of their exported CSVs and exact table IDs, not to overwrite them blindly or duplicate them in a mod.

## Immediate next work block: retained export and scene/data audit
1. Run `tools/translation/x1_ptbr_diagnostic.ps1` again against the same default Zohar data selection as the prior diagnostic, but with `-KeepExtractedFiles`. Do not change `DataRoot` between runs if it was set previously; use the same value as before. It writes the full extracted CSVs only under the user's local Temp directory and prints the path.
2. Keep all CSVs, extracted strings and assets local. Share only the textual aggregate report/path, never upload the extracted folder or source strings.
3. Audit the 483 scene files and 36 data tables separately: determine translated versus unchanged cells, locate the 183 event-item discrepancy, and distinguish files already translated in the converted game from missing project-side executable text. Do not infer 100% from heuristics.
4. In parallel, continue reviewing only unmapped executable owners with explicit code/ELF evidence. Keep ambiguous groups `msg00.0`, `msg00.1`, `text.3` and flagged rows excluded until proved.
5. Then investigate font/glyph support and localized images/textures, before final ISO conversion, in-game runtime checks and Windows packaging.

## Known local paths
- ZMOD: `C:\Users\Yago\Desktop\Demais pastas\zohar-0.4.1-windows-x86_64\zohar-0.4.1-windows-x86_64\zmod.exe`.
- Fork checkout: `C:\Users\Yago\project-zohar-ptbr`.
- Diagnostic script: `tools\translation\x1_ptbr_diagnostic.ps1` inside that checkout.
- User ISO path and hash remain registered in section 6; do not ask again.
- Existing extracted base text CSV root: `%TEMP%\\x1-zohar-base-babb94a78ded4fa59b5e0896b9768c2\\text\\`.
- Bridge dump and adapter reports remain local at the paths recorded earlier.

## Remaining project scope
Scene/script text and table coverage; any further player-visible executable strings not safely mapped yet; PT-BR font/glyph checks; necessary graphic asset replacements; conversion plus runtime verification of opening, menus, field, dialogue, battle and terminal; final Windows x86_64 package. Episode II/III are not active. Do not claim the entire project is nearly done.


### 22/12/2026 — retained diagnostic export and scene/data baseline refreshed

The user reran `x1_ptbr_diagnostic.ps1` through a child PowerShell process with `-ExecutionPolicy Bypass` and `-KeepExtractedFiles`. It completed successfully (`DIAGNOSTIC_EXIT=0`); no machine execution-policy settings were changed.

Local retained export: `%TEMP%\\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\\`. Text report: `%TEMP%\\zohar-x1-ptbr-diagnostic-retained-20261222.txt`.

Fresh results:
- Text: 491 CSVs / 12,264 rows; scenes: 483 files / 9,610 rows / 2,796 Portuguese-heuristic signals; native program text: 2,654 rows / 0 heuristic signals. These are indicators only, not a translation percentage.
- Data tables: 36 CSVs / 4,898 records / 375 heuristic signals.
- The per-table data counts match the published table inventory except `field/event-items.csv`: local export has 72 records rather than the documented 255. This accounts for the entire 183-record difference between local 4,898 and documented 5,081 totals.
- `zmod info --game x1 data/karakama/evtitem.dat` reports a raw file of 9,216 bytes in `main.zpk`. Since each record is 0x80 (128) bytes, this is exactly 72 records. The fork's data-table source comment and the independent translation-tool documentation describe 255 records of 0x80 bytes. This is a real discrepancy to investigate, not yet proof whether the converted pack was truncated, the source image differs, or the reference count needs qualification.
- Event-items rows: 36 of 72 trigger Portuguese heuristics.
- Other visible-data signals: terminal pages 248/326; guide 59/135; keywords 6/245; mails 3/81; mail-tree 5/128; plug-ins 5/6; segment texts 11/64; item boxes 2/601. All remaining table counts were captured in the user's console output.
- Selected twins: 15 PNGs / 4 indexes (font0: 4, font1: 4, cfwin: 6, title_obj: 1). This is a limited selection, not the full inventory of text-bearing graphics.

### Updated executable-table totals after OV02 aliases

The previously reported 1,085 encoded / 197 refused totals were before the new OV02 aliases. The new candidate contains 1,097 encoded rows and 199 flagged refusals across six executable text families: the 12 additional safe OV02 rows increased the total by 12, while the two newly mapped OV02 rows are refused for hide/lock. Total bridge candidates represented: 1,296 (=1,097 encoded +199 flagged refusals). Do not unlock flags in bulk. The consolidated candidate and original draft remain separate; no ZPK has been created/installed.

### Immediate next work

1. Use the retained export to generate an aggregate-only audit of the 483 scene CSVs: per-file rows and heuristic signal counts, grouped ST/SCE/other, zero-signal files and top signal-density files. Do not print text values.
2. Independently extract only `data/karakama/evtitem.dat` with `zmod extract --raw` to a fresh temporary folder and verify the exact bytes/128-byte record count. Keep output local. Then investigate whether the original ISO's chain-0 entry has 72 or 255 records; the existing generic `region` TOC preflight fails on `XENOSAGA.00` at offset 0x029116, so do not claim the ISO's source file length from the current main.zpk alone.
3. After these checks, prioritize the terminal tables and scene volumes with the strongest evidence of already translated content; build an ID-based coverage ledger and avoid duplicating translations.

Never publish the retained folder, report, extracted text strings or raw evtitem file to GitHub.


### 22/12/2026 — scene audit and evtitem fixed-size loader investigation

The user audited the retained export:
- 483 scene files, 9,610 rows; classification by filename: 312 `ST####` field-map files (6,821 rows), 170 `SCE#####` story-event files (2,787 rows), one other file (2 rows).
- User's script reported 281 scene files with heuristic signals, 202 with zero, one file with every row signaled, and zero duplicate IDs. The manually pasted regex appears altered (its final character class contains ordinary `a/o`), so the per-file signal totals/ranking must be recalculated by extracting the exact `$ptPattern` from `tools/translation/x1_ptbr_diagnostic.ps1`. The reliable earlier diagnostic's total is 2,796 heuristic signals; it is not a coverage percentage.
- Event-item CSV: 72 unique IDs (1–72), no empty names or descriptions, 36 rows with heuristic Portuguese signs.
- Isolated `zmod extract --raw` confirmed the file inside `main.zpk` is 9,216 bytes = 72 complete records of 128 bytes; no remainder. This confirms the Zohar pack's event-item file is 72 records, not just a CSV parsing artifact.

New independent source evidence raises the severity of the discrepancy:
- The matching decompilation `OpokXeno/xsg-i-decomp` at commit `5c0dc1cc877a11e797464171b2ce85fbcf2f174d` defines `EVT_ITEM_COUNT 255`, record size `0x80`, and `EvtItemTbl[255 * 0x80]` in `src/main/create_evt_item_get_task.c`.
- `src/main/init_uwamono_sys.c` defines `EVT_ITEM_TABLE_SIZE 0x7F80` (32,640 bytes), clears the 255-record destination, reads `data\\karakama\\evtitem.dat`, and copies exactly `EVT_ITEM_TABLE_SIZE` bytes into `EvtItemTbl`.
- The same decompilation's `documentation/formats/maps-and-field-data.md` says `evtitem.dat` is 32,640 bytes / 255 records and documents 39 item-box rows that reference event-item IDs above 72. If the 72-record file is what the game actually receives, those names are absent and those event-item displays could be blank. This is now a concrete potential gameplay/data integrity problem, not merely a count mismatch.
- Zohar's `x1_table_forms.cpp` exports as many 0x80-byte records as are present in the file; its 72-row output matches the 9,216-byte pack. Do not pad the file, synthesize the missing 183 rows or edit the table until the original ISO's source entry has been measured.
- The user's earlier generic ISO TOC parser fails on `XENOSAGA.00` at offset `0x029116` because a filename fails ASCII validation. The TOC file-entry lengths remain encoded in its header, so next try a strictly read-only tolerant scan that ignores only non-ASCII name validation while preserving all record length/offset calculations, then locate `karakama\\evtitem.dat` and read/hash its content through `ChainReader`. If parsing loses structural alignment or cannot find the exact path, stop and report the offset; do not guess.
- Known local paths: ISO is in section 6; extractor `C:\\Users\\Yago\\Xenosaga1PythonExtractor`; Zohar raw copy `%TEMP%\\x1-evtitem-raw-check-1ee958c146374e0a80173f8019380952\\files\\data\\karakama\\evtitem.dat`; retained scene tree `%TEMP%\\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\\text\\scenes\\`.

Next actions:
1. Use a tolerant, read-only parser on the original ISO to get the exact `evtitem.dat` size/hash and compare it with the 9,216-byte main.zpk file.
2. Re-run scene per-file signal counts using the actual regex read from the diagnostic source, and sort by signal count rather than percent alone.
3. If original ISO has 32,640 bytes but main.zpk has 9,216, inspect the conversion pipeline and fix only the conversion/truncation cause; if the ISO itself has 9,216, investigate the translated disc's data and compare with game code before deciding on a safe repair.

### 22/12/2026 — corrected scene ranking and provisional ISO EVTITEM comparison

The user reran the scene audit using the exact `$ptPattern` line extracted from the checked-in diagnostic script. This supersedes the earlier per-file ranking that used a manually pasted regex:
- 483 scene CSVs / 9,610 rows / 2,796 heuristic signals.
- 281 files have one or more signals; 202 have none.
- ST field maps: 312 files / 6,821 rows / 2,167 signals.
- SCE story events: 170 files / 2,787 rows / 629 signals.
- Other: one file / two rows / zero signals.
- Highest absolute signal counts: ST2110 132/473 (27.9%); ST0060 81/228 (35.5%); ST1210 66/135 (48.9%); ST0160 63/183 (34.4%); ST0010 47/139 (33.8%); ST1211 44/93 (47.3%); ST2160 39/77 (50.6%); ST0140 39/88 (44.3%); ST1742 39/109 (35.8%); ST0511 37/67 (55.2%); ST1800 36/88 (40.9%); ST1802 36/90 (40.0%); ST1220 35/116 (30.2%); ST1080 32/71 (45.1%); ST0100 32/78 (41.0%). Signals are only language heuristics, not translation coverage.

The user's read-only ISO test reported one exact karakama/evtitem.dat match in chain 0:
- Sector 3537; uncompressed; stored/logical size 9,216 bytes; 72 complete 128-byte records; no remainder.
- SHA-256: ef8ae744e3e40a021b754609cf1b5386c3e4b7cb4f898c951321d3d3161433bd.
- The extracted main.zpk raw copy has the same 9,216-byte size and SHA-256; byte comparison was true.
- The tolerant scan read 169,984 TOC bytes, parsed 8,613 file records and tolerated 34 non-ASCII names, but then stopped on a truncated entry at 0x0297ca. Since the decomp/extractor reference describes 8,573 chain-0 entries and a complete TOC ending in its filler pattern, this scan is not a completed/independently validated full TOC parse. It did locate the target before stopping, but its filler detection must be validated, including both MONOLITHSOFT Xenosaga Episode.1 and Episode.2 variants, before treating the full archive scan as closed. Do not hide this parser caveat.

The matching decompilation at OpokXeno/xsg-i-decomp commit 5c0dc1cc877a11e797464171b2ce85fbcf2f174d was inspected further:
- EVT_ITEM_COUNT is 255 and each slot is 0x80 bytes; EvtItemTbl is a 32,640-byte destination.
- InitUwamonoSys clears EvtItemTbl, calls xglCdReadFile for data/karakama/evtitem.dat into WorkEnd, then copies a fixed 0x7F80 bytes from WorkEnd into the destination.
- xglCdReadFilePart reads the actual stored file length rounded to 2,048-byte sectors. For an uncompressed 9,216-byte entry, that means a 10,240-byte read region, not 32,640 bytes. The subsequent fixed-size copy therefore reads 22,400 bytes beyond the bytes supplied by that file read. This is an apparent read-past-file-buffer condition, but the destination source is shared work memory and its contents/initialization at that moment have not been established; do not label it a confirmed runtime bug yet.
- dataEvtItmNameGet computes the 0x80-byte slot by index without a visible range check. The decomp documentation says only event items 1–72 have names and 39 item-box rows refer to IDs above 72. That is a credible runtime-risk lead, not proof that all such rows are reachable or that the displays are corrupted.
- The decomp format document calls the file 32,640 bytes while its own item description says only records 1–72 are used; the user's current ISO entry is 9,216 bytes. This physical-size discrepancy remains unresolved until the TOC is fully validated and the exact reference-disc variant is established.

Current conclusion: the current main.zpk raw evtitem.dat matches the 9,216-byte payload recovered by the user's provisional ISO scan, so there is no evidence of truncation between that recovered entry and the pack. Do not pad the file, invent records 73–255, change the converter, or create/install a ZPK yet. Next:
1. Revalidate the ISO TOC with the extractor's full filler recognition and confirm it reaches the filler sentinel with the expected number of entries; re-check that the same target record is found exactly once.
2. If that survives, independently audit item-box rows with event-item IDs above 72 and then trace whether those box records are referenced by actual map units/scenes.
3. Continue scene translation planning from the corrected ST/SCE ranking; keep all extracted dialogue and local binary data off GitHub.

No ISO, local extraction or draft was modified; no ZPK was created or installed.
### 22/12/2026 — full ISO TOC validation and item-box reachability investigation

The user completed a corrected, read-only parse of the entire XENOSAGA.00 TOC:
- TOC length 169,984 bytes / 83 sectors; real entry region ends at byte offset 168,196.
- Filler signature is `Hacked by BahaBulle (c)2016` (28 bytes including NUL); exact repeated filler suffix confirmed.
- Parser now stops exactly at filler start: 8,573 file records and 74 directory records, matching the decomp/extractor reference. Exit 0, no structural errors.
- `karakama\evtitem.dat` found exactly once, sector 3537, uncompressed, 9,216 bytes, exactly 72 complete 128-byte records, no remainder.
- SHA-256 `ef8ae744e3e40a021b754609cf1b5386c3e4b7cb4f898c951321d3d3161433bd`; byte-identical to the raw file independently extracted from `main.zpk`.
- The TOC/entry comparison is now closed for this ISO and current `main.zpk`. No evidence of conversion truncation. The earlier count mismatch was caused by the modified TOC filler signature, not extra file entries.

Important source tracing for the next item-box audit (same decomp commit `OpokXeno/xsg-i-decomp@5c0dc1cc877a11e797464171b2ce85fbcf2f174d`):
- Zohar's `games/x1/convert/x1_table_forms.cpp` exports `field/item-boxes.csv` with `id` numbering from 0 and columns `kind`, `item`, `count`, `chance`, `money`.
- Event-item table field is `kind=event_item`; `item` is the actual event-item ID, not the item-box index. The documented 39 high IDs refer to table rows whose `kind` is event_item and whose `item` is above 72.
- `ItemUnitInfo.itemNo` lives at offset `+0x1A2` in a Uwamono unit's argument area (the low-level `ItemUnitInfo` view has two leading bytes then the `itemNo` halfword). `Unit.setArgs(offset,value,size)` writes those argument bytes; Uwamono `mapType` is at argument offset 0 and itemNo at offset 2.
- `InitUwamono` dispatches mapType 4 to `InitItemBox`; `InitItemBox` uses `info->itemNo` as an index into `ItemBoxTbl` and only rejects values >=602. The box-open task later loads `category` and `item` from that row; for event-item category it calls `GetItemName`, which indexes `EvtItemTbl` by the event-item ID.
- Consequently the 39 high event-item table rows are not automatically 39 placed or reachable boxes. To establish practical impact, identify which `itemNo` indices are actually supplied to item-box Uwamono instances in the scene/map data. The `text/scenes` translation CSVs only contain text rows, so do not treat their text contents as a source-code placement index.
- The decomp docs say records 1–72 have names and 73–255 are empty, but the measured ISO file only supplies 72 records. The fixed 32,640-byte copy in `InitUwamonoSys` remains a possible read-beyond-file-buffer concern, but the contents of memory after the 10,240-byte sector-rounded read have not been proved; do not call it a confirmed bug.

Next local validation: aggregate-only inspect `%TEMP%\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\tables\field\item-boxes.csv` for the exact 39 high event-item rows, listing only row IDs / item IDs / counts. Then trace whether those table row IDs appear as `itemNo` arguments in any placed item-box or item-symbol units, without printing raw dialogue or committing extracted data.

No local source assets, strings, ISO or ZPK were changed; no ZPK was created or installed.


### 22/12/2026 — upstream 0.4.2 FMV port and static item-table reachability audit

Upstream check and port:
- Confirmed the latest upstream release/tag is `0.4.2`, pointing to `OpokXeno/project-zohar@b9614546a4ea3404fe13d57d6652da23225e16a6` (upstream `main` is at the same commit).
- Compared the upstream changes since the fork's common base `edad942ec37448c0740d9e282a8aaea24f88583e`. The relevant change for the active Episode I work is `c951c0150f1d18ea35c0aa7b53c96f68dc9ef159`: the HD FMV conversion performance improvement and FCC color-matrix handling for replacement movies. Earlier X1/X2/X3 technical files checked in this pass were already in sync with upstream.
- Ported the 0.4.2 video converter, header, technical documentation and upstream filter tests. Updated the project version to 0.4.2. Preserved the fork's Windows CI workflow and integrated `test_zv_filter` into the Windows test selection and CMake target (including the FFmpeg conditional definition/link).
- Files changed: `.github/workflows/ci.yml`, `CMakeLists.txt`, `base/services/video/zv_convert.cpp`, `base/services/video/zv_convert.h`, `docs/base/video.md`, `tests/CMakeLists.txt`, `tests/test_zv_filter.cpp`.
- Commit: `c0d11e975a4fe743a701219461aa3b56fdaf7afd` (`upstream: port 0.4.2 HD FMV conversion improvements`). Pushed normally to `work/ptbr-compat`; no force-push, merge, rebase or base change.
- The other upstream change `c395098e70ec3405d6ffd8ef44b9dce91b136b8e` is a general F1/debug-overlay navigation and UI feature. It was not ported in this block because it is unrelated to the active Episode I translation/conversion issue; reconsider only if a concrete project need appears.

Confirmed GitHub Actions result for the port:
- Run [`51113107584`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51113107584), head `c0d11e975a4fe743a701219461aa3b56fdaf7afd`: completed successfully.
- Windows x86_64 configuration and build succeeded; the PowerShell 5.1 diagnostic-script check and both Python adapter/mapping tests succeeded.
- CTest selected 10 tests: 8 passed, 2 were explicitly skipped, 0 failed. `test_zv_filter` passed, along with `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert`, `test_game_convert`, `package_archive` and `legal_scan_archive`. `test_text_forms` and `test_zr_image_replace_default` were skipped and must not be counted as passes.
- The Windows x86_64 archive was uploaded as an Actions artifact (not a GitHub Release): artifact ID `17571456273`, size 33,044,324 bytes, SHA-256 `959a61878955947be6ec4b82da30fda1df057c984d0f1a04f5ee86b3384baf01`. Artifact URL: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51113107584/artifacts/17571456273.
- Current branch comparison after this commit: `work/ptbr-compat` is 194 commits ahead and 0 behind `main`; merge base remains `edad942ec37448c0740d9e282a8aaea24f88583e`.

Static item-table scene-reference audit (public decomp source only):
- Used `OpokXeno/xsg-i-decomp@5c0dc1cc877a11e797464171b2ce85fbcf2f174d`. Its format documentation identifies the 39 high event-item table rows as item-box table indices 467–500 and 546–550.
- Confirmed from `scripts/src/xeno/Uwamono.java` that six-argument Uwamono creation uses map type 4 for serials 28677/28680 (item boxes) and map type 5 otherwise. `InitItemSymbol`/ `SetItemSymbolRsrc` in `src/main/create_evt_item_get_task.c` show that the ordinary table-backed item symbol is serial 28672 (0x7000); serials 0x7009–0x700E select fixed resources without reading `ItemBoxTbl`, and special symbols return through their special path.
- Searched and parsed the matching scene-script constructor calls: 138 candidate files for box serials 28677/28680 and 150 candidate files for table-backed symbol serial 28672 (156 unique files across the combined search). Checked each relevant six-argument constructor's final `itemNo` argument, including non-literal/dynamic argument forms.
- No placed box or table-backed item-symbol constructor in those scene scripts supplied a literal index in 467–500 or 546–550. No dynamic `itemNo` argument was found in those constructor calls either. This means the available decomp scene scripts provide no evidence that the 39 high rows are referenced by placed boxes/table-backed item symbols. It does not prove that no other runtime path can access those rows, and it is not a substitute for correlating against the user's local CSV/export or ISO.
- The audit was read-only and used public decomp source. The local `field/item-boxes.csv`, extracted map data and ISO were not available to this session; no private extraction, dialogue or binary was uploaded or committed.

Current status and next work:
1. The 0.4.2 HD FMV conversion improvement is ported and its Windows CI is confirmed green, with the two skips above still outstanding as skips.
2. The high-row item-table question has a static scene-script result: no explicit or dynamic placed box/table-symbol references to indices 467–500 or 546–550 were found. The local `field/item-boxes.csv` aggregate-only cross-check remains pending because that local file is not accessible from GitHub; do not claim it was inspected in this session.
3. Continue Episode I translation planning from the corrected ST/SCE ranking already recorded above. Keep raw dialogue, local CSV exports, extracted map data, ISO and ZPK off GitHub.
4. Do not pad `evtitem.dat`, invent missing records, modify the conversion pipeline based on the 39 rows, or create/install a ZPK without new evidence. No ZPK was created or installed in this block.


### 22/12/2026 — aggregate-only scene ranking and item-table audit added

This block adds a repeatable, local-only audit helper for the next user-side Episode I data pass. It does not add or upload any extracted game data, source dialogue, item names, descriptions, ISO content, or ZPK.

Changes in `work/ptbr-compat`:
- Added `tools/translation/x1_scene_data_audit.py` (Python standard library only). It receives the exact PT-BR heuristic regex from the existing PowerShell diagnostic, scans local `text/scenes/*.csv`, groups results into ST / SCE / other, and sorts the top 20 scene files by absolute signal count (then signal percentage and filename).
- The helper reads `tables/field/item-boxes.csv` and reports only zero-based row IDs, event-item IDs above 72, quantities and money. It separately counts high-ID rows that are potentially effective rewards (`money == 0` and `count > 0`), because the game ignores item fields when money is nonzero.
- It reads `tables/field/event-items.csv` only for row count and maximum numeric ID. It never serializes any event-item name or description.
- The parser supports the converter's numeric reference output with an optional appended label, such as `73 (display name)`, by keeping only the leading numeric ID. It does not need or print the label.
- Modified `tools/translation/x1_ptbr_diagnostic.ps1` to invoke the helper with the exact .NET regex, compare the helper's scene file/row/signal totals against the existing PowerShell counters, and fail closed if they differ. The report adds ST/SCE/other totals, top-scene ranking and numeric event-item row references.
- Updated `docs/x1/translation-diagnostics.md` and added the new synthetic test to the Windows GitHub Actions workflow.

Commits in this block (in branch order):
- `250d6fca6b49991319fb2f29af43d56f7a058e36` — initial helper / diagnostic integration.
- `5ce94f211cf577811096b255346abcee2337a79d` — fixed Python translation of the .NET Unicode-letter class. The first CI run failed its Unicode-boundary regression (`4 != 2`); this fix passed the helper test and PowerShell parse check in the next run.
- `8ac18f77f93ac6d96f716b9ead498a07389420b9` — added a regression for numeric item IDs with appended labels. Its first CI run exposed a double-escaped regular expression and failed the numeric-label case.
- `873fc520f8bb5dc5d8ed3e424b22368f8185aba1` — corrected the numeric-label regular expression to accept the exported `ID (name)` shape. The current source uses `r"([+-]?\d+)(?:\s+\([\s\S]*\))?"` and the regression covers a synthetic label, while asserting the name is absent from helper output.

CI state at this handoff update:
- Run [`51118900933`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51118900933), head `250d6fc`: failed at the first aggregate helper regression because the Python conversion of `\p{L}` mishandled the existing character class. This failure is recorded; it is not counted as a pass.
- Run [`51119078473`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51119078473), head `5ce94f2`: later cancelled by a newer push after the aggregate helper's synthetic tests and PowerShell 5.1 syntax check completed successfully. Configure/build/CTest did not finish.
- Run [`51119322777`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51119322777), head `8ac18f7`: failed the new numeric-label regression because the helper regex was double-escaped. This was corrected in `873fc52`.
- Run [`51119439825`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51119439825), head `873fc52`: at the time of this update, helper tests, X1 bridge tests, X1 adapter tests, and the PowerShell 5.1 syntax check passed; CMake Configure also completed successfully. The Windows Build step was still running. No final workflow conclusion or CTest result is available yet. Do not report this run as successful until it completes.
- No test was run against the user's local CSVs in this session; those files are not available through the repository. The prior static public-decomp scene-script scan found no literal or dynamic box/item-symbol `itemNo` constructor references to table indices 467–500 or 546–550, but that does not establish all possible runtime access paths.

Current branch comparison when this section was written: `work/ptbr-compat` at `873fc520f8bb5dc5d8ed3e424b22368f8185aba1`, 199 commits ahead and 0 behind `main`; merge base remains `edad942ec37448c0740d9e282a8aaea24f88583e`. No merge, rebase, force-push, base change, public release, upstream write, ZPK creation or ZPK installation was performed.

Next:
1. Verify the final outcome of run `51119439825` and, if it did not finish, run CI again on the corrected branch head. Record actual build, CTest pass/skip/fail counts and artifact status.
2. The user can rerun `tools/translation/x1_ptbr_diagnostic.ps1` against the existing converted Episode I data; the new section will print the local top-scene ranking and numeric high event-item rows. The full diagnostic still contains its pre-existing small heuristic text samples, so keep the whole report and extracted CSVs local and share only the new aggregate counts / row IDs / numeric item IDs / counts / money plus error text.
3. Compare those local row IDs against map-unit `itemNo` references only when supported by actual map/script evidence. Do not assume a row is used merely because it exists in `item-boxes.csv`.
4. Continue planning scene translation from the ranked ST/SCE set and the documented script-volume import constraints. Do not add source dialogue or user-extracted data to GitHub. No ISO, source strings, CSV export or binary data was changed or committed by this block.

### 22/12/2026 — CI finalizado para a auditoria agregada local

Confirmação posterior ao checkpoint anterior:
- Workflow [`51119439825`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51119439825), commit de código `873fc520f8bb5dc5d8ed3e424b22368f8185aba1`, terminou com conclusão `success`.
- Testes sintéticos Python: os três passos de teste (bridge X1, adapter X1/font-aware e auditoria agregada scene/data) concluíram com sucesso.
- Verificação de sintaxe do script PowerShell 5.1: sucesso.
- CMake Configure e Windows Build: sucesso.
- Conversores sintéticos de disco: sucesso.
- CTest selecionou 10 testes: **8 passaram, 2 foram skipped e 0 falharam**. Passaram `test_zv_filter`, `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert` e `test_game_convert`. `test_text_forms` e `test_zr_image_replace_default` continuam explicitamente skipped; não os contar como aprovados.
- Arquivo ZIP Windows x86_64 criado e enviado como Actions artifact (sem criar GitHub Release): ID `17574165478`, tamanho 33.044.226 bytes, SHA-256 `8af57adc58343ffc44ff2bab0819c529d355df414bec5fb4168f4071f6fe2d52`, expira em 22/03/2027. URL: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51119439825/artifacts/17574165478.
- Warnings de depreciação de Node/actions e warnings do compilador de dependências não alteraram a conclusão do workflow; não houve step com falha.
- O job ainda podia estar fechando as ações pós-job no primeiro poll; o workflow e o upload do artifact foram depois confirmados como concluídos com sucesso.

O teste local que falta deste bloco não requer nova extração: os dados já estão preservados em `%TEMP%\\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\\`. Executar o helper `tools/translation/x1_scene_data_audit.py` nesse diretório, passando a regex canônica lida de `x1_ptbr_diagnostic.ps1`, para inspecionar apenas IDs numéricos das linhas `event_item` acima de 72, quantidade, moeda e total de `event-items.csv`. Não mostrar, copiar nem enviar nomes/descrições/conteúdo de diálogo. Em seguida, correlacionar apenas os índices de tabela realmente referenciados por unidades de mapa quando o formato/mapa de origem estiver estabelecido; a existência de uma linha não prova que ela seja usada.

Nenhum dado local foi enviado ao GitHub, nenhum ISO foi alterado, nenhum ZPK foi criado ou instalado. A branch de código permanece `work/ptbr-compat`; não houve merge, rebase, force-push ou alteração do repositório upstream.

### 22/12/2026 — conferência local dos 39 registros event_item acima de 72

O usuário executou o helper de auditoria agregada contra a extração local já preservada em `%TEMP%\\zohar-x1-audit-f8cafe0510ff4373b446650d3ef4014f\\`. Resultado confirmado:
- `field/item-boxes.csv`: 601 registros no total.
- 39 registros `kind=event_item` com ID acima de 72, todos em linhas zero-based 467–500 e 546–550.
- Os 39 são recompensas efetivas: `count=1` e `money=0`.
- IDs associados: linhas 467–494 mapeiam item IDs 73–100; linhas 495–500 usam ID 100; linhas 546–550 usam ID 90.
- `field/event-items.csv`: 72 registros, maior ID 72. Portanto, os IDs citados pelas 39 recompensas não possuem registros correspondentes no CSV/tabela extraída.
- O resultado foi produzido sem nomes, descrições ou diálogo; nenhum arquivo local foi alterado ou enviado ao GitHub.

Interpretação: a discrepância de tabela existe e não é descartável como linhas de recompensa inativas. Ainda não se demonstrou que essas 39 linhas sejam referenciadas por caixas ou símbolos posicionados em mapas reais. A auditoria estática anterior dos scripts públicos de cena não encontrou argumentos `itemNo` explícitos ou dinâmicos nesses intervalos, mas não cobre necessariamente dados binários de posicionamento de unidades. Não concluir que as 39 recompensas são alcançáveis ou que há um bug em runtime.

Próxima etapa: identificar, com base no formato de dados e no conversor do projeto, onde os mapas/unidades de campo armazenam o índice `ItemUnitInfo.itemNo`. Fazer primeiro um inventário estrutural read-only das entradas já exportadas ou um probe agregado local que relate apenas IDs/contagens de `itemNo`, sem texto de jogo. Só então cruzar esses índices com as 39 linhas acima. Não editar `evtitem.dat`, não sintetizar registros 73–255, não mudar o conversor nem gerar/instalar ZPK até essa correlação e a origem do bloco de memória usado pelo runtime estarem demonstradas.

### 22/12/2026 — formato real de criação das unidades e alcance dos 39 índices

A revisão do formato dos mapas e dos scripts confirmou onde a referência às caixas é armazenada:
- Os arquivos `data/map/MC_*.id` são dados de colisão/undulação e locators (pontos nomeados). Não são um inventário binário de caixas posicionadas.
- O jogo mantém `MapUnit[64]` como array de unidades. `MAP_initUnit()` limpa os slots ao iniciar uma cena; os objetos `xeno.Uwamono` são instanciados pelas classes de cena através de `Toolkit.getPeer` / `Unit_CreateUwamono`.
- Em `scripts/src/xeno/Uwamono.java`, o construtor de seis argumentos escreve o primeiro argumento (serial) como identidade do objeto, usa map type 4 para serial 28677/28680 (caixa) e map type 5 para o caminho de símbolo baseado na tabela, e grava o último argumento `n2` em `setArgs(2, (short)n2, 2)`. Esse valor é o `ItemUnitInfo.itemNo`, isto é, o índice zero-based da linha de `ItemBoxTbl`, não o ID do event item.
- `SetSymbol()` cria um novo símbolo e copia o mesmo `itemNo` da caixa de origem. Portanto, a caixa e seu símbolo partilham o índice de linha.
- `create_evt_item_get_task.c` confirma que `ItemBoxTbl` é consultada pelo índice `itemNo`; o campo `item` na linha dessa tabela é então o ID de event item. São dois níveis de ID diferentes.

Cross-check com a auditoria estática dos scripts públicos já registrada acima:
- Foram examinados 138 arquivos candidatos para serials de caixa 28677/28680 e 150 candidatos para o símbolo baseado em tabela 28672 (156 arquivos únicos); os argumentos finais, incluindo valores não literais/dinâmicos, foram examinados.
- Nenhum índice `itemNo` no intervalo 467–500 ou 546–550 apareceu nesses construtores. O código público de cena, portanto, não fornece evidência de que as 39 linhas altas sejam colocadas como caixas ou símbolos nas cenas analisadas.
- A nova leitura documental dos mapas confirma que procurar esses índices nos arquivos `.id` seria o caminho errado: a colocação das unidades vem dos scripts; os locators do `.id` fornecem posições de referência.

Risco restante no carregamento da tabela:
- `InitUwamonoSys()` zera as tabelas globais e depois lê `itembox.dat` e `evtitem.dat` para o buffer em `WorkEnd`. O tamanho lógico confirmado do `evtitem.dat` local é 9.216 bytes; uma leitura CD ocupa 10.240 bytes com o arredondamento de setor. O código decompilado, porém, copia `EVT_ITEM_TABLE_SIZE = 255 * 0x80 = 32.640` bytes desse endereço para `EvtItemTbl`.
- Isso comprova que a cópia solicita 22.400 bytes além da região preenchida pela leitura arredondada do arquivo. O conteúdo da memória de trabalho depois dos 10.240 bytes não foi medido; não presumir que seja zero, nem que contenha nomes válidos. O destino é uma tabela global de 32.640 bytes e o ID 100 está dentro do limite nominal de 255, mas as posições 73–255 não vieram do arquivo local.
- Como não foram encontrados usos estáticos das linhas de caixas altas nos scripts examinados, não há evidência de que os IDs de event item 73–100 sejam solicitados durante o fluxo normal dessas cenas. Ainda assim, essa evidência estática não prova ausência absoluta de chamadas construídas dinamicamente ou outros caminhos de runtime.

Conclusão operacional:
- As 39 linhas altas da tabela local existem e são recompensas efetivas, mas não há referência de colocação identificada para elas nos scripts públicos de cena que foram auditados.
- Não é necessário pedir ao usuário outro comando PowerShell neste checkpoint; a auditoria local de linhas já fechou. Próximo trabalho deve concentrar-se em documentar a cobertura/limites do rastreamento estático e prosseguir com o planejamento de tradução de cenas, sem modificar `evtitem.dat`, inventar registros, alterar o conversor ou produzir/instalar ZPK.
- Nenhuma ISO, extração, CSV, diálogo ou asset local foi alterado ou enviado ao GitHub.

### 22/12/2026 — ledger local de cobertura textual por ID

Nova ferramenta no commit `87eacd6644deb28ade15964af858db38f20e194e`:
- `tools/translation/x1_scene_data_audit.py` agora pode emitir `x1-local-text-coverage-ledger-v1` com IDs de linhas que acionam o detector heurístico, separados por cada um dos 483 arquivos de cena e por coluna textual.
- A allowlist cobre `text/scripts/system.csv`, terminal pages/mails/keywords/plugins/guide, save-place names, segment labels e event-item names/descriptions. Colunas de referência/contexto como mail tree, item-box links e nomes anexados a referências numéricas ficam fora.
- `--ledger-out` grava o JSON somente com caminhos relativos, IDs, nomes de colunas e contagens; nenhum valor de texto, descrição, speaker/context ou diálogo é serializado. A ferramenta recusa destino dentro da raiz da extração para preservar os CSVs exportados.
- O resumo de stdout contém apenas agregados e o caminho do ledger. Sinal heurístico não equivale a tradução confirmada; IDs sem sinal também não significam necessariamente inglês.
- Adicionado teste sintético que verifica os IDs por campo e garante que os textos privados de fixture não aparecem no ledger. Atualizado `docs/x1/translation-diagnostics.md` com o uso local.
- Commit de código: `87eacd6644deb28ade15964af858db38f20e194e` (`feat: add ID-only Episode I text coverage ledger`).

CI para esse commit:
- Workflow [`51127760996`](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51127760996) foi disparado por push.
- Passaram os testes X1 overlay-to-table, adaptador font-aware, novo audit de scene/data e verificação de sintaxe PowerShell 5.1.
- Na última checagem, CMake Configure ainda estava em andamento; Windows Build, CTest e arquivo de release estavam pendentes. **Não registrar como CI verde até o workflow terminar com success.**
- A última verificação upstream desta sessão confirmou release `0.4.2` e upstream `main` em `b9614546a4ea3404fe13d57d6652da23225e16a6`; nenhuma mudança upstream posterior a portar. O `main` do fork continua na base `edad942ec37448c0740d9e282a8aaea24f88583e`.

Próxima ação: confirmar o resultado final do workflow; em caso de sucesso, pedir uma única execução local do helper com `--ledger-out` usando a extração já preservada. Revisar somente os IDs e contagens do ledger para priorizar os volumes/tabelas com cobertura PT-BR incompleta. Manter o JSON ID-only na máquina do usuário até ele optar por compartilhar; nunca enviar as CSVs ou o texto extraído ao GitHub.


### 22/12/2026 — mudança de escopo confirmada pelo usuário: 100% da tradução existente na ISO

Este checkpoint **substitui** qualquer indicação anterior de que a próxima etapa seria traduzir/redigir textos de cena ou preencher linhas sem português. O usuário não deseja retradução. O objetivo é extrair e integrar exatamente o que já foi traduzido na ISO local, com fidelidade, até que todo esse conteúdo possa ser visto no Project Zohar recompilado. Qualquer conteúdo que não esteja traduzido na ISO deve continuar original.

#### Resultado do ledger ID-only enviado pelo usuário

Arquivo recebido: x1-ptbr-text-coverage-ledger-f08674e19e38426a932d24db2135b4f5.json. O JSON não contém frases, nomes, descrições ou diálogo; contém apenas caminhos, IDs e contagens.

- Cenas: 483 CSVs / 9.610 registros / 2.796 IDs com sinais heurísticos de português; 281 arquivos com ao menos um sinal.
- ST: 312 arquivos / 6.821 registros / 2.167 sinais.
- SCE: 171 arquivos / 2.789 registros / 629 sinais.
- Tabelas de texto humano incluídas no ledger: 369 células/IDs com sinais no total. Destaques: terminal pages 248/326; guide 59/135; segment texts 11/64; keywords 6/245; plugins description 5/6; mail subjects 3/81; event-item descriptions 36/72 e names 1/72. Save-place fields e system script não tiveram sinais.
- Os 2.796 sinais de cena e 369 sinais de tabela **não são uma contagem comprovada de traduções nem de conteúdo faltando**. A regex pode gerar falsos positivos e falsos negativos. Não calcular porcentagem de tradução a partir disso.
- A contagem por tipo no ledger atual é 171 SCE + 312 ST. Isso deve ser tratado como a classificação fornecida por este artefato, distinta de resumos agregados anteriores que separavam um arquivo de tipo residual.

#### Descoberta arquitetural confirmada na documentação do fork

- docs/x1/translations.md descreve os textos de cena como constantes dos volumes .evt que o conversor carrega do disco.
- docs/x1/translation-diagnostics.md esclarece que as tabelas de cena refletem os recursos localizados do disco convertido, enquanto os textos de menus/batalha/título/minijogos são tabelas inglesas da implementação nativa do port, não strings automaticamente copiadas do executável original do PS2.
- Assim, não tratar os sinais de cenas como trabalho de tradução/importação pendente sem antes comparar o conteúdo do volume convertido com a fonte. Priorizar a integração do texto do executável/overlays e auditar separadamente as tabelas binárias e os assets visuais.

#### Estado técnico já obtido — não repetir sem necessidade

- O bridge e o adaptador de importação já mapeiam/encodam partes das tabelas do executável/overlays com o codec real do projeto.
- O candidato de seis tabelas passou zmod diff e zmod check, ambos com exit 0, zero erros e zero conflitos: menus.csv (297), battle.csv (762), title-and-terminal.csv (17), card-game.csv (1), casino.csv (8), agws-game.csv (12). Não foi criado nem instalado ZPK.
- O agregado anterior mais recente foi de 1.097 entradas codificadas e 199 recusas hide/lock, sem warnings de codec aceitos e sem liberação de flags. Reavaliar recusas individualmente somente com evidência de conteúdo visível ao jogador; nunca liberar tudo em lote.
- A auditoria de imagens ainda é parcial: 15 PNGs de twins selecionados e quatro índices não representam todo o conteúdo visual da tradução.
- O caso evtitem.dat tem 72 registros efetivamente presentes na ISO e no main.zpk local. Não preencher os IDs ausentes nem sintetizar dados; esse assunto permanece uma discrepância de conteúdo/reachability e não deve ser confundido com retradução.

#### CI do ledger concluída

Workflow 51127760996, commit 87eacd6644deb28ade15964af858db38f20e194e: **success**.
- Passaram: testes X1 de overlay-to-table mapping, import adapter font-aware, auditoria agregada scene/data, sintaxe PowerShell 5.1, configure, build Windows x86_64, testes sintéticos de conversores e geração do arquivo ZIP.
- CTest: 10 selecionados, 8 aprovados, 2 skipped (test_text_forms e test_zr_image_replace_default), 0 falhas.
- Artefato zohar-windows-x86_64: ID 17578765438, 33.044.150 bytes, SHA-256 7aad1cbc56785eed610ea97b66d07a468aef9f547fc2e306f7236306acaad50b, expira em 22/03/2027. Nenhuma GitHub Release foi publicada.

#### Próxima ordem de trabalho

1. Não repetir a extração completa nem pedir novos CSVs se os arquivos locais preservados servirem. Usar o ledger apenas para direcionar verificações de integridade.
2. Fechar o caminho dos textos do executável/overlays: comparar a fonte PT-BR da ISO, os mapeamentos de proprietário/ID, o texto resultante do mod e as tabelas nativas do port. Ampliar a cobertura apenas com mapeamento estrutural provado, preservando exatamente a tradução original.
3. Fazer um inventário determinístico das 36 tabelas de dados e dos arquivos textuais/visuais associados, separando o que o conversor já preserva do que precisa de mod/bridge.
4. Auditar integralmente fontes/glyphs e imagens/texturas alteradas pela tradução; as contagens parciais anteriores não encerram essa área.
5. Validar no runtime os menus, batalha, terminal, cenas, diálogos, guia, telas e demais recursos que tenham conteúdo PT-BR recuperado. Classificar qualquer lacuna como não suportada ou não traduzida na ISO; não inventar uma tradução.

Nenhum dado textual extraído, ISO, CSV, imagem ou asset local foi enviado ao GitHub. Nenhuma ISO foi alterada; nenhum ZPK foi criado/instalado; não houve merge/rebase/force-push, alteração de main, upstream ou publicação de Release.


### 22/12/2026 — auditoria visual ampliada sem exportar conteúdo ao GitHub

Commits de código na branch `work/ptbr-compat`:
- `eb7c32d99f4e190a45c68b4aaa0fc2afd2fb6dc7`: adiciona auditoria metadata-only das imagens JPEG incorporadas às páginas UML do terminal e amplia a seleção de twins de interface.
- `4a6869e3bf189d3b49441650594f24a4a372b83d`: amplia o inventário de imagens JPEG avulsas dentro de `data/`.
- `57d71778414f9917a151251a7855db300743f489`: limita a extração avulsa a `data/**.jpg` e `data/**.jpeg`, reconhece as duas extensões no helper e acrescenta teste sintético para imagens em subpastas. Este é o HEAD de código deste checkpoint.

#### Famílias de texturas verificadas contra o código do conversor

O inventário de `games/x1/convert/x1_texture_twin.cpp` tem 26 conjuntos estáticos de textura registrados:
- 17 arquivos estáticos sob `data/tanaka/` usados pelo Network Casino.
- 9 arquivos em outras pastas, incluindo title objects, radar, janelas/menus do campo, sheet do terminal e status/menu/cursor da batalha.
- A seleção do diagnóstico também cobre os conjuntos dinâmicos de esboços do cassino (`NN_Y1`, `NN_Y2`, `NN_W1`–`NN_W4`, para NN de 01 a 30) e as folhas do monitor `data/texture/fm*.xtx`.
- As fontes `font0.tex` e `font1.tex` continuam incluídas.
- A comparação estática confirmou que as famílias registradas pelo conversor estão cobertas pelos padrões do novo diagnóstico. Isso não inclui todas as texturas de cenário/mundo e não substitui o dump de texturas durante o jogo para recursos de outros containers ou gerados em runtime.

#### JPEGs de páginas do terminal e arquivos avulsos

O novo `tools/translation/x1_uml_image_audit.py`:
- Lê, em extração local, somente os metadados estruturais das páginas `data/umn/*.uml`: cabeçalho UML, oito referências de imagem, offsets e slots.
- Valida os JPEGs referenciados nos slots e os JPEGs avulsos `.jpg`/`.jpeg` encontrados sob `data/`.
- Emite JSON `x1-uml-image-audit-v1` apenas com caminhos relativos, slot/place, offsets, dimensões, bytes e SHA-256. Não serializa texto da página nem pixels.
- O diagnóstico grava esse ledger fora da pasta temporária de extração, de modo que os arquivos brutos locais podem ser removidos sem perder o índice. O ledger é local; nunca enviar as páginas UML ou imagens ao GitHub.
- `tools/translation/test_x1_uml_image_audit.py` exercita offsets válidos/inválidos, dimensões, duplicatas e garante que texto de fixture e pixels não aparecem no JSON.

O script `tools/translation/x1_ptbr_diagnostic.ps1` agora exporta as famílias de twins acima e, numa extração bruta separada, apenas as páginas UML e os JPEGs de `data/`. Não faz extração completa do disco, nem envia qualquer arquivo local.

#### Tabelas de texto nativas do port

Uma conferência da árvore `games/x1/text/` e das unidades de origem encontrou seis famílias de conteúdo de Episode I:
- `main.en.txt` → `menus.csv`
- `ov01.en.txt` → `battle.csv`
- `ov02.en.txt` → `title-and-terminal.csv`
- `ov10.en.txt` → `card-game.csv`
- `ov11.en.txt` → `casino.csv`
- `ov12.en.txt` → `agws-game.csv`

Os grupos de código correspondentes são `MAIN`, `OV01`, `OV02`, `OV10`, `OV11` e `OV12`, todos com bridge já implementado. Existe ainda `ssd.en.txt`, com duas strings internas do driver SSD. A revisão de `ssd_init.c`/ `ssd_data.c` identifica uma como identidade do módulo e outra como copyright; o caminho inspecionado não demonstrou que sejam apresentadas numa tela do jogador. Portanto, essas strings ficam classificadas como metadados internos provisoriamente, não como uma lacuna comprovada de localização do jogo. Se um dump/runtime revelar que aparecem na interface, reabrir o escopo.

#### CI para o último commit

Workflow `51195770696`, commit `57d71778414f9917a151251a7855db300743f489`:
- Passaram: overlay-to-table mapping, import adapter font-aware, audit agregado de scene/data, novo teste sintético de imagens UML/JPEG e validação de sintaxe PowerShell 5.1.
- Windows tools e restauração da biblioteca de vídeo passaram.
- Na última verificação, CMake Configure ainda estava `in_progress`; Build, CTest e arquivo ZIP ainda pendentes. **Não considerar CI verde nem usar o artefato como build validada até o run terminar em success.**
- Os runs anteriores `51195163504` e `51195261339` foram cancelados automaticamente quando novos commits chegaram à branch; não são falhas de código. O run efetivo é `51195770696`.
- Nenhum artefato novo foi confirmado até este checkpoint; nenhuma GitHub Release publicada.

#### Ordem de trabalho depois deste checkpoint

1. Confirmar o resultado final do workflow `51195770696` e registrar artefato somente se a build terminar com sucesso.
2. Fornecer ao usuário o diagnóstico atualizado e obter apenas o ledger `x1-uml-image-ledger-*.json` e agregados seguros necessários; não pedir nem receber os arquivos UML/JPEG, CSVs com texto ou imagens extraídas.
3. Comparar a presença do texto localizado nas seis famílias do executável/overlays com o mapeamento e as tabelas efetivas do port; ampliar só com proprietários/IDs estruturalmente provados. Os 199 itens hide/lock permanecem recusados sem revisão individual.
4. Verificar os ledgers de JPEG e twins para decidir quais imagens já são preservadas pelo conversor e quais não têm um caminho renderizável; para o restante, usar dump runtime quando necessário.
5. Validar no runtime que o conteúdo PT-BR já existente e suportado aparece. Distinguir explicitamente conteúdo preservado automaticamente, integrado via mod/bridge, ainda não suportado pelo port e não traduzido na ISO. Não preencher lacunas com tradução nova.

Nenhuma ISO foi alterada; nenhum ZPK foi criado/instalado; nenhum texto, CSV, UML, JPEG ou outro asset local foi enviado ao GitHub. Não houve merge/rebase/force-push, alteração de `main`/upstream ou publicação de Release.


### 22/12/2026 — flags do extrator separadas e proteção permanente a linhas locked

A documentação atual do Xenosaga1PythonExtractor distingue:
- `hide`: mantém certas linhas fora da lista principal (debug, japonês de ferramentas, IDs, paths, formatos, fragments/linhas não desenhadas). Uma linha oculta pode ser traduzida apenas quando há evidência de que realmente aparece no jogo.
- `lock`: bloqueio estrutural para identificadores, flags, nomes de classe/membro, speaker args não desenhados, palavras-chave, nomes de natives, ponteiros e dados binários. Não é elegível para importação textual.

A auditoria local anterior encontrou 197 recusas: 65 hide-only e 132 hide+lock, nenhuma lock-only. As 65 hide-only foram classificadas como 18 debug/format, 24 labels japonesas de ferramentas de desenvolvedor e 23 fragmentos não verbais; as 132 hide+lock foram classificadas como 54 caminhos/nomes de arquivo, 77 identificadores internos e uma palavra de ponteiro. Logo, essas recusas já auditadas não representam 197 strings de jogador perdidas. Ainda assim, não transformar essa classificação em liberação geral.

#### Alteração de segurança no adaptador

O adaptador anterior tinha um único `--include-flagged`/`include_flagged`, que podia ignorar tanto `hide` quanto `lock`. Isso não respeitava a semântica distinta dos flags e criava uma possibilidade de editar estrutura por engano.

Novo comportamento em `tools/translation/x1_text_import_adapter.py`:
- Qualquer linha com `lock` é recusada incondicionalmente, mesmo quando possui também `hide`.
- Linhas só com `hide` continuam recusadas por padrão.
- A opção `--include-hidden` aceita apenas linhas hide-only, e só deve ser usada numa revisão individual quando houver evidência de que a string aparece no jogo.
- `--allow-warnings` continua separado e não libera hide nem lock.
- O relatório do adaptador agora contabiliza `hidden_rows_seen`, `hidden_rows_included` e `locked_rows_refused`.
- Testes sintéticos garantem que linhas locked nunca são incluídas, mesmo com `--include-hidden`, e que os dois opt-ins são independentes.

#### Inventário de strings do port

A árvore atual contém estas contagens de chaves de texto nativas: MAIN 685, OV01 1.254, OV02 104, OV10 416, OV11 69, OV12 123 e SSD 2. Total: 2.653 chaves. A documentação `docs/x1/translations.md` anteriormente informava 103 para OV02 e 12.268 linhas totais; os arquivos de texto atuais têm 104 chaves em OV02 e 12.269 linhas no total. Corrigido para refletir o catálogo presente no branch e adicionado teste para manter as contagens consistentes. SSD continua classificado como metadado de driver, sujeito a reavaliação apenas se runtime mostrar sua aparição ao jogador.

#### Restrição de colaboração

O usuário informou que não tem mais cota de anexos no ChatGPT Free. **Não pedir novos uploads/anexos nem solicitar que compartilhe JSON, CSV, imagem, ISO, log ou arquivo exportado.** Continuar com revisão estática, testes no GitHub Actions, atualização de código e handoff. Quando uma ação local for indispensável, deixá-la automatizada e com resultados legíveis no próprio PC; não tornar o avanço dependente de anexar outputs ao ChatGPT. Não pedir que o usuário cole arquivos extensos.

Este checkpoint não alterou ISO, pacotes, arquivos extraídos ou assets; nenhum ZPK foi criado/instalado; nenhum dado de jogo foi enviado ao GitHub. Não houve alteração de `main`/upstream, merge, rebase, force-push ou Release.


### 22/12/2026 — suporte estrutural às strings de recursos do Network Casino

Commits na branch `work/ptbr-compat`:
- `5cdd536b31c05a65b02cabfa8351af8aefb5cfa9`: expõe as strings do recurso `data\tanaka\CASINO.res` em duas tabelas de dados.
- `44304ea5f249fa57f5b1227295ca777ab4adcd48`: validação do formato, preservação dos bytes após NUL, IDs canônicos, teste sintético completo e inclusão do teste no CTest do CI.
- `5405d15c9b6de69dcf3c3e7e1cb1602aab11443d`: esclarece nos documentos de tradução que as strings de `CASINO.res` não pertencem ao catálogo de textos do overlay OV11.

#### Formato confirmado e tabelas

A documentação/formato de Episode I e os acessores do minigame confirmam:
- `CASINO.res` tem tamanho exato de 7.488 bytes.
- 51 prêmios começam em `0x0008`, com stride `0x7C`: preço, `name[40]` e `description[80]`.
- Quatro ofertas de moedas começam em `0x18BC`, com stride `0x20`: preço e `description[28]`.
- A partir de `0x193C` ficam os IDs de efeitos sonoros e, em `0x1D3C`, o indicador de debug. Esses campos não são editados pelas tabelas.

O extrator expõe:
- `minigames/casino-prizes.csv`: 51 linhas, colunas `name` e `description`.
- `minigames/casino-offers.csv`: quatro linhas, coluna `description`.

O importador agora exige exatamente 7.488 bytes, rejeita campos sem NUL, valores que excedem o espaço fixo e IDs de linha não canônicos (por exemplo, `prize:00`). Ao editar um texto, escreve somente os novos bytes e o NUL terminador; os bytes residuais após o NUL original são preservados, assim como preços, configuração da roleta, IDs de som e debug. A leitura e a escrita continuam usando o codec de texto de Episode I.

A distinção de localização é obrigatória: `casino.csv` é a tabela textual do overlay OV11 (incluindo captions do viewer e prompts); os novos arquivos `minigames/casino-*.csv` são strings de dados de `CASINO.res`. As novas tabelas não acrescentam IDs ELF ao bridge OV11 e ainda precisam ser comparadas diretamente ao conteúdo local da ISO PT-BR antes de serem consideradas traduzidas.

#### Testes e CI

O teste sintético `test_x1_fixed_text_tables` foi expandido para verificar as 51/4 linhas, exportação e importação sem alterações, edição das primeiras e últimas entradas, round-trip, preservação de todos os bytes fora do texto escrito, NUL terminador, limites dos campos, IDs/colunas inválidos, tamanho curto/longo do arquivo e strings sem terminador. Ele usa fixture sintética; não exige ISO nem dados locais do jogo.

A execução anterior `51202529769` (commit `5cdd536`) terminou em success, mas seu filtro CTest ainda não incluía `test_x1_fixed_text_tables`; portanto ela não validou esse teste.

A execução efetiva da correção é o workflow `51205491408`, run #63, commit `44304ea5f249fa57f5b1227295ca777ab4adcd48`. Na última consulta:
- Os quatro testes Python de tradução/bridge/auditoria e a validação PowerShell 5.1 passaram.
- Ferramentas Windows e restauração de dependências passaram.
- CMake Configure terminou com `success`; Build estava `in_progress`; CTest e arquivo ZIP permaneciam pendentes. Ainda não havia artefato desse run.
- **Não considerar esse commit validado até o run terminar e seu CTest incluir o teste novo.** Nenhuma Release foi publicada.

O checkpoint visual anterior foi confirmado: workflow `51195770696`, commit `57d71778414f9917a151251a7855db300743f489`, terminou em success. CTest selecionou 10 testes, 8 passaram, 2 foram skipped (`test_text_forms` e `test_zr_image_replace_default`), zero falhas. Artefato `zohar-windows-x86_64`: ID `17606236607`, 33.044.200 bytes, SHA-256 `22700ef2f2322a222a6027b00b9468d4ea32c85758ea3d84aaf12e72d58fbce9`. Nenhuma Release foi publicada.

#### Documentação e estado da branch

- `docs/x1/data-tables.md` agora registra 38 tabelas, 18 arquivos e 5.136 linhas; o total de células reportado com colunas de informação é 50.937.
- `docs/x1/translations.md` e `docs/x1/translation-diagnostics.md` separam as strings de recurso do Casino do catálogo do overlay OV11 e deixam explícito que a presença das tabelas não confirma conteúdo PT-BR na ISO do usuário.
- A comparação imediatamente antes deste registro documental mostrou 217 commits à frente e zero atrás; este commit é apenas atualização de handoff, sem mudança de código. Base `main`: `edad942ec37448c0740d9e282a8aaea24f88583e`; nenhuma merge/rebase.
- A release/tag upstream 0.4.2 (`b9614546a4ea3404fe13d57d6652da23225e16a6`) foi revisada. As mudanças relevantes já estavam portadas no fork antes deste bloco; nenhuma nova alteração de upstream foi identificada como necessária para esta etapa.

#### Próxima ordem de trabalho

1. Confirmar o resultado final do workflow `51205491408`, incluindo o output do CTest e o artefato somente se a build terminar com success.
2. Continuar a comparação da fonte da ISO PT-BR com as seis famílias de textos do executável/overlays e com as tabelas de dados nativas; manter separados os textos de programa, os dados binários e os assets visuais.
3. Comparar localmente os valores de `CASINO.res` da ISO PT-BR com as 55 entradas exportadas. Não assumir tradução nem inventar conteúdo. Nenhum arquivo local, ISO, CSV ou recurso do jogo deve ser enviado ao GitHub.
4. Prosseguir com o inventário determinístico das tabelas, fontes/glyphs e imagens/texturas, priorizando lacunas comprovadas. Validação em runtime ainda é necessária para confirmar o que aparece ao jogador.

Nenhuma ISO foi alterada; nenhum ZPK foi criado/instalado; nenhum dado de jogo foi adicionado ao GitHub. Não houve alteração de `main`/upstream, merge, rebase, force-push ou publicação de Release.


### 23/12/2026 — correção da falha de compilação do teste sintético do Casino

#### Resultado confirmado do primeiro CI com o filtro atualizado

Workflow `51205491408`, run #63, commit `44304ea5f249fa57f5b1227295ca777ab4adcd48`: **failure** na etapa Build. O log completo identifica três erros `-Werror,-Wmisleading-indentation` no novo `tests/test_x1_fixed_text_tables.cpp`:
- `all_cells()`: loops aninhados sem chaves e `return` na mesma linha/indentação.
- `expect_only_text_writes()`: loop de verificação de bytes com o `if` após o loop interno sem separação estrutural.
- A compilação do executável de teste foi interrompida; CTest, Release archive e upload do ZIP foram skipped. Não houve execução do novo teste nem artefato desse run.

A falha não foi de configuração ou de `games/x1/convert/x1_table_forms.cpp`; foi a formatação do arquivo de teste sob `-Wall -Wextra -Werror`.

#### Correções enviadas

- `59f4320f5fdc225f1a780f1c83271426ee84ab83`: adiciona chaves explícitas aos loops sinalizados.
- `d7f28a63bcc488d4d0ae133d9cd3c8c7e1f3e16c`: formata o arquivo completo do teste com blocos explícitos e inclui `<cstddef>`. Nenhum assert ou cenário de teste foi removido.
- O workflow #64, run `51207332464`, associado ao commit intermediário `59f4320`, foi cancelado automaticamente pelo controle de concorrência quando chegou o commit formatado final. Não é uma falha de código.
- O workflow atual é #65, run `51207413041`, commit `d7f28a63bcc488d4d0ae133d9cd3c8c7e1f3e16c`. Na última consulta, os testes Python de bridge/adaptador/auditorias e a validação PowerShell 5.1 passaram; ferramentas Windows e dependências passaram; CMake Configure terminou com `success`; Build estava `in_progress`; CTest e arquivo ZIP permaneciam pendentes. Nenhum artefato ainda existia. Não marcar como aprovado até o run concluir com success.

#### Estado da branch

Comparação consultada depois do commit de formatação: 222 commits à frente de `main`, zero atrás (antes desta atualização documental); base `edad942ec37448c0740d9e282a8aaea24f88583e`. Nenhum merge, rebase ou force-push. Nenhuma alteração foi feita no upstream; a versão upstream mais recente verificada continua 0.4.2 (`b9614546a4ea3404fe13d57d6652da23225e16a6`).

#### Próximas tarefas

1. Conferir workflow #65 até o fim. Se falhar, ler o log da nova falha e corrigir a causa; não fazer retry cego. Se passar, confirmar que o CTest lista e executa `test_x1_fixed_text_tables`, e registrar resultado/artefato.
2. Só depois retomar a comparação local das 55 strings de `CASINO.res` com a fonte PT-BR da ISO e continuar o diagnóstico do conteúdo localizado já existente. Não pedir novos anexos nem enviar dados da ISO ao GitHub.
3. Continuar a auditoria das demais tabelas de dados, fontes/glyphs e recursos visuais; runtime ainda precisa confirmar a apresentação ao jogador.

Nenhuma ISO foi alterada; nenhum ZPK foi criado/instalado; nenhum conteúdo protegido do jogo foi enviado ao GitHub. Nenhuma Release foi publicada.


#### Lacuna adicional encontrada no diagnóstico PowerShell

A revisão de `tools/translation/x1_ptbr_diagnostic.ps1` encontrou que a lista `$patterns` ainda não inclui `data/tanaka/CASINO.res`. Assim, embora o extrator do Zohar agora exponha `minigames/casino-prizes.csv` e `minigames/casino-offers.csv`, esse diagnóstico local ainda não exporta nem conta as 51 linhas de prêmios e quatro ofertas.

Correção pendente para o próximo bloco, depois que o workflow #65 fechar:
- Incluir `data/tanaka/CASINO.res` em `$patterns` e `$infoPaths`.
- Adicionar contagens explícitas de 51 prêmios e quatro ofertas no relatório, sem imprimir nem enviar conteúdo ao GitHub.
- Estender a verificação PowerShell do CI para garantir que o recurso continue no manifesto do diagnóstico.

O workflow #65 não deve ser cancelado para fazer essa alteração: primeiro concluir a validação do teste C++ do Casino atualmente em Build.

### 23/12/2026 — Casino fixed-resource diagnostic and CI checkpoint

#### Confirmed Windows build containing the CASINO.res adapter

Workflow [#65](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51207413041), run `51207413041`, commit `d7f28a63bcc488d4d0ae133d9cd3c8c7e1f3e16c`, completed successfully.

- Windows x86-64 configure and build passed.
- The selected CTest set contained 11 tests: 9 passed, 2 skipped (`test_text_forms` and `test_zr_image_replace_default`), zero failures.
- The newly added `test_x1_fixed_text_tables` passed.
- Artifact `zohar-windows-x86_64`: ID `17611825591`, 33,060,191 bytes, SHA-256 `dcb90e535524aa05eba7d10605f3dcfd622c6f33b0b23d00fc4cd862e5d62c58`.
- This is an Actions test artifact, not a published Release. Release job was skipped. It contains the fork's Windows 0.4.2 package; the outer artifact wraps the actual `zohar-0.4.2-windows-x86_64.zip` archive. No game data is included.

#### Casino resource added to the local diagnostic

Commit `86f6b620362ee6448f3832d8041119e2ae61084b` (`fix: include Casino resource in local PT-BR diagnostic`) changes:

- `tools/translation/x1_ptbr_diagnostic.ps1`: adds `data/tanaka/CASINO.res` to extraction and `info` manifests; counts `minigames/casino-prizes.csv` and `minigames/casino-offers.csv` separately; reports extracted counts against 51 prizes and four offers, with a warning if either count differs.
- `.github/workflows/ci.yml`: checks that the resource is present exactly twice (extract and info manifests), as well as the counters, table paths and report markers.
- `docs/x1/translation-diagnostics.md`: documents the local Casino export without implying that exported rows are translated.

The new counter uses normalized relative paths, so it works with both Windows and slash-separated paths. The per-table summary also retains the existing Portuguese heuristic signal counts. All extracted strings, CSVs, ISO bytes and report samples remain local; none is sent to CI or committed.

#### PowerShell CI encoding correction

Workflow #66, run `51212227096`, failed only in its new source-marker assertion. The PowerShell 5.1 parser and all four Python checks had passed. The test command's temporary script interpreted literal accented Portuguese as ANSI, so the string comparison saw mojibake; this did not indicate invalid source encoding or a diagnostic syntax error.

Commit `1a6fd829a2f6d66c4babbea247f3e672c7681eb0` (`test: make Casino diagnostic assertion encoding-safe`) builds the Portuguese marker from Unicode code points (`[char]0xEA` and `[char]0xED`) inside the test script. It also checks ASCII-safe portions of the warning. This changes the CI assertion only; the user-facing diagnostic report remains in Portuguese.

#### Current CI #67 state at checkpoint

Workflow [#67](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51212393875), run `51212393875`, targets commit `1a6fd829a2f6d66c4babbea247f3e672c7681eb0`.

At the latest query:
- All four Python tests passed: X1 overlay-to-table mapping, font-aware import adapter, aggregate scene/data audit, and embedded UML image audit.
- PowerShell 5.1 syntax check and the new Casino manifest/counter assertions passed.
- Windows tools installation and movie-decoder dependency restore passed.
- CMake Configure was still in progress; Build, synthetic-disc CTest, and artifact upload had not run yet. Do not mark #67 successful until it completes.

#### Next actions

1. Wait for workflow #67's final conclusion. If it fails, inspect the job log and fix the specific cause; do not retry blindly. If it passes, record Build, CTest (including `test_x1_fixed_text_tables`) and artifact details.
2. Use the fork's new Windows test build, not the older upstream 0.4.1 `zmod.exe`, to run the updated local PowerShell diagnostic against the user's existing Episode I packs/ISO. The user's existing ISO path remains documented above; do not ask for another upload.
3. Keep exported CSVs, strings and the ISO on the user's machine. Compare the 51 prize and four offer strings against the pre-existing PT-BR ISO data locally. Do not retranslate, infer translations from the source language, or share raw strings. Report only counts/IDs and whether source values matched.
4. Do not modify or synthesize `CASINO.res` contents until exact source comparison proves what is already localized and any byte layout/codec checks are complete.

The branch remains based on `main` commit `edad942ec37448c0740d9e282a8aaea24f88583e`; latest comparison at this checkpoint was 225 commits ahead, zero behind. No merge, rebase, force-push, upstream change, public Release, ISO modification, ZPK pack/install, or upload of protected game data occurred.


### 23/12/2026 — CI #67 and first local Casino diagnostic completed

#### CI #67 — Windows build and tests passed

Workflow [#67](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51212393875), run `51212393875`, commit `1a6fd829a2f6d66c4babbea247f3e672c7681eb0`, completed successfully.

- Windows x86-64 Configure and Build passed.
- PowerShell 5.1 syntax and Casino extraction/info manifest assertions passed.
- All four Python audit tests passed.
- CTest ran 11 selected tests: 9 passed, 2 skipped (`test_text_forms`, `test_zr_image_replace_default`), 0 failed. `test_x1_fixed_text_tables` passed.
- Artifact `zohar-windows-x86_64`: ID `17612799314`, 33,060,181 bytes, SHA-256 `61b5600808b1f7aea00e556b55d6b95f5c5f3276690824e61bc48e9568a13bea`.
- Release job was skipped. This is an Actions artifact, not a published Release.

#### First user-side diagnostic — successful

The user ran the diagnostic with the fork's new `zmod.exe` from the 0.4.2 Windows package against the existing local Episode I data. The report was generated on 2026-12-22 at 22:06 local time.

Confirmed:
- `data/tanaka/CASINO.res` resolves from the existing `main.zpk`; `zmod info` returned exit code 0.
- All 51 prize rows and all 4 coin-offer rows were extracted: `Network Casino: 51/51` and `4/4`.
- The diagnostic exported 1,128 selected game files to a temporary directory; no ISO rebuild or modification was performed.
- Heuristic Portuguese signals appeared in 43/51 prize rows and 0/4 offer rows. This is only a lexical/diacritic heuristic, not proof of correct or complete localization. The 8 prize rows without a signal and all 4 offers need exact comparison against the existing PT-BR source before deciding whether anything is missing.
- The report counted 12,264 text rows across 491 CSVs (9,610 scene rows and 2,654 program-table rows). These aggregate heuristic counts are not translation-completeness percentages.
- The diagnostic's temporary extraction and report remain local to the user's machine. No extracted game strings, ISO data, CSVs, or diagnostic reports were uploaded or committed.

#### Next work

1. Continue the local-only comparison of the 51 prize and 4 offer rows with the already translated data present in the user's ISO / existing converted source. Do not ask for ISO, CSV, JSON, or logs to be uploaded; do not retranslate strings already present.
2. First determine an exact byte/record-level source match and distinguish localized strings from untranslated ones. No CASINO resource patch, ZPK creation, or installation until this comparison and layout/codec validation are complete.
3. Keep scope on Episode I. No Episode II/III work, public Release, upstream modification, main-branch change, merge/rebase, or changes to the user's ISO.


### 23/12/2026 — CASINO.res ISO-to-main.zpk byte identity confirmed

The user ran a read-only, direct binary comparison between the original local PT-BR ISO's chain-0 `data\\tanaka\\CASINO.res` and the raw `CASINO.res` extracted by the new 0.4.2 fork `zmod.exe` from the user's existing Zohar data root.

Result:
- ISO resource size: 7,488 bytes.
- Zohar-extracted resource size: 7,488 bytes.
- Both SHA-256: `c4dd873780a1dc7307c8116d2a3e89cd66542c870a60c2e835db6602159b4160`.
- Byte-for-byte comparison: **identical**.
- The source was found exactly once in the fully parsed chain-0 TOC; decompression, if applicable, was handled according to the TOC flag.
- The earlier local diagnostic exported 51/51 prize rows and 4/4 offer rows from this same Zohar data root.

Conclusion: the original PT-BR ISO's complete `CASINO.res` is already preserved in the user's current `main.zpk` without any byte changes. The 43/51 heuristic Portuguese signals and 0/4 signals in the table export do not imply omissions: the heuristic is not a translation detector, and exact binary identity is the authoritative result for source preservation. **Do not make a Casino text mod, re-import these 55 strings, or retranslate them.** Casino resource integration is closed at the ISO-to-pack preservation level. Runtime visual verification may still be included in the broader final in-game pass, but no resource repair is indicated.

Local-only comparison paths and script were under `%TEMP%`; no ISO, raw resource, CSV, hash ledger, or extracted game data was uploaded. No ISO modification, ZPK creation/install, or Release occurred.

#### Next work

1. Move on from `CASINO.res` to other evidence-backed Episode I content gaps, keeping the user's rule: reuse the translation already present in the ISO and leave anything untranslated in the original language.
2. For data-table resources, distinguish original-source byte preservation from whether the native port actually displays the corresponding resource/fields correctly. Avoid treating heuristic Portuguese counts as translation coverage.
3. Preserve all local source data on the user's PC. Do not request another attachment or upload; do not create/install a mod pack until the remaining Episode I gaps and runtime behavior are understood.


### 22/12/2026 — next resource-preservation audit prepared

#### Upstream check before continuing

Checked upstream release [0.4.2](https://github.com/OpokXeno/project-zohar/releases/tag/0.4.2) and upstream `main` at `b9614546a4ea3404fe13d57d6652da23225e16a6`. Comparing the fork's common base `edad942ec37448c0740d9e282a8aaea24f88583e` to that upstream head shows seven commits:
- Episode I's HD font shadow fix (`b8a2e73`) is already present byte-for-byte in `games/x1/src/main/xgl_font.c` and `tests/test_x1_font_hd_shadow.c`.
- The HD FMV filter/performance and FCC-matrix change (`c951c01`) is already present byte-for-byte in `base/services/video/zv_convert.cpp`, `zv_convert.h`, `tests/test_zv_filter.cpp` and `docs/base/video.md`.
- The other post-base changes are X2/X3-only, the F1 debug-overlay navigation/HiDPI feature, or the 0.4.2 version bump. No new change in those groups is required for the current Episode I translation objective. No upstream code was copied or modified.

#### Local-only raw resource identity audit added

Commits:
- `485a41a1b4ed597128498f49bfa8b7003f4031ae` — adds `tools/translation/x1_resource_identity_audit.py`.
- `f89c01d80a9fcadd0b38e52914288de7fda507ef` — adds offline manifest tests.

The helper compares selected files from the user's original translated ISO with Zohar's `zmod extract --raw` output. It covers:
- 17 fixed files that back the Episode I binary data tables, including all battle/menu/shop/field sources, Casino, and terminal tables;
- all `data/umn/*.uml` terminal pages;
- all `data/umn/event*.txt` guide files;
- all `data/scene/*.evt` dialogue/event containers.

It reads both chain TOCs, recognizes the local `Hacked by BahaBulle (c)2016` filler, expands ARX entries using the public extractor's decoder, and compares the actual bytes. Output contains paths, sizes, hashes only, never resource contents. No ISO, CSV, resource bytes, dialogue or local reports are part of the GitHub changes.

The helper's manifest test checks case/slash normalization, all 17 fixed resources, and each selected file family. CI is extended with a dedicated test step; **the new CI run still needs to finish before this tool is called validated**.

#### Next action

After CI passes, have the user run one local batch extraction with the helper's exact fixed paths and wildcards, then run the helper against the same translated ISO and default Zohar data root used for the successful Casino comparison. The first goal is to determine which of the remaining data tables, terminal pages/guide files, and scene containers are byte-identical between the ISO and `main.zpk`; investigate only concrete differences. Do not retranslate, alter the ISO, create/install a ZPK, or ask the user to upload files.


### 22/12/2026 — resource audit test correction and CI #72 checkpoint

- Initial CI run #70 (`51216375867`, commit `884ebec794cf44305e61c6c0f2e5643b35e4af36`) reached the new resource-audit test and failed only because Python's `fnmatch` lets `*` match slash characters. The test correctly exposed that `data/umn/*.uml` must not match nested paths.
- Commit `bf1f90ec97c6d3c1bbc382f463727a6b062a95bc` changed the helper to compare path components independently; commit `e2635806609e9f2cedb273748e94f0b96a4de720` added regression assertions for direct-child versus nested paths.
- CI run #72 (`51216524418`, commit `e2635806609e9f2cedb273748e94f0b96a4de720`) is currently in progress. Confirmed successful steps: all four Python tests, including the new resource identity manifest test; PowerShell 5.1 diagnostic syntax/manifest check; Windows tools setup; and movie-decoder dependency restore. At this checkpoint, CMake Configure was still running, while Build, CTest and archive upload were pending. Do not call the full workflow successful until the final run conclusion is `success`.
- The helper was inspected after the correction. Its matching is path-segment-aware; the report remains restricted to paths, sizes, SHA-256 hashes and aggregate counts, with no game resource contents.
- No local ISO, extracted resources, CSVs, scene text, UML pages, or packs were read by CI or included in GitHub. The helper itself is local-only and the test uses only synthetic path strings.


### 23/12/2026 — resource identity helper CI #72 passed; chain-1 ISO TOC requires local inspection

#### CI #72 — complete success

Workflow [#72](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51216524418), run `51216524418`, head `e2635806609e9f2cedb273748e94f0b96a4de720`, completed successfully.

- All five Python audit/tests passed, including the new path-segment manifest test.
- PowerShell 5.1 source/manifest verification passed.
- Windows CMake Configure and full Build passed.
- CTest selected 11 tests: 9 passed, 2 skipped (`test_text_forms`, `test_zr_image_replace_default`), zero failures. `test_x1_fixed_text_tables` passed.
- Artifact `zohar-windows-x86_64`: ID `17613263747`, 33,060,212 bytes, SHA-256 `e7bd642d1dd47d863f9c9b79f45e335ff7c76e1b87f53207c12e1e919c2a6995`. This is an Actions artifact, not a public Release.

#### User-side first batch attempt — chain 1 TOC parse error

The user successfully ran `zmod extract --game x1 ... --raw --quiet` for the selected data-table resources, terminal UML/guide files and scene EVT files. The subsequent helper failed while parsing `XENOSAGA.10` at TOC offset `0x001c36`:
`AUDIT_ERROR: XENOSAGA.10: bad file name at 0x001c36`.

Important distinctions:
- The failure occurred in the independent Python ISO TOC parser, not in `zmod extract`.
- The earlier direct chain-0 comparison for `CASINO.res` succeeded with the same ISO and verified exact bytes/hash.
- The new helper currently parses every available chain, so the failure likely belongs to chain 1 (the TOC `XENOSAGA.10`); do not assume chain 0 or the user's packs are damaged.
- No raw resource comparison results were produced by this first batch attempt. Do not claim data-table/terminal/scene coverage based on it.
- The raw extraction was created under a generated `%TEMP%\zohar-x1-resource-identity-<guid>` path in the user's PowerShell session; the variable `$rawRoot` remains available in that same session if it has not been closed.

#### Next diagnostic

Inspect only the chain-1 TOC bytes around offset `0x001c36`, after applying the same locally known TOC filler marker used in the successful Casino chain-0 audit. Print the chain IDs, TOC sizes, parser outcomes, and a small hex window around the failure; do not dump any game resources or ask for ISO/CSV attachments. Determine whether the entry is a different valid TOC encoding, a filler marker/phase issue, or an unsupported patched-ISO variation. Then update the helper to parse/skip chains explicitly with a visible partial result rather than silently ignoring a failed chain. Retain chain-1 scene EVT coverage only when the TOC can be safely parsed and cross-checked.


### 23/12/2026 — local TOC filler alignment fix; CI #74 passed; 929-resource identity audit complete

The detailed user diagnostic confirmed the actual cause of the earlier parser error:
- Chain 0 `XENOSAGA.00`: 83 sectors, 8,573 entries, TOC parses successfully.
- Chain 1 `XENOSAGA.10`: 4 sectors, repeated local marker begins at offset `0x001c24` (alignment 4 modulo 32); parser then misread its initial `H` byte as a compressed-entry flag and reached the false filename error at `0x001c36`.
- Chain 2 `XENOSAGA.20`: 3 sectors, same local filler begins at `0x001534` (alignment 20 modulo 32); it produced the analogous false filename error at `0x001546`.
- This is an alignment assumption in the external Python ISO TOC parser's stock filler recognition, not an error from Zohar's extraction and not evidence of a corrupt ISO. Chain 0 and the Casino resource comparison already parsed and matched exactly.

Fix:
- Commit `1cc69290c9891a7431035d153cd9eb064ca6c17a` adds a local wrapper around the extractor's TOC filler recognizer. In addition to the extractor's original phase-aware checks, it recognizes when a full repeated marker sequence begins exactly at the parser's current position, independent of global offset.
- Commit `5ed20f619c35b9c63f748106d5b13041c2b5c871` adds synthetic regression tests for a repeated marker at an unaligned byte offset and for rejecting a position one byte inside that marker.
- It preserves validation of actual TOC entries and their filenames; it does not skip chains or ignore parse errors.
- CI run #73 (`51219447572`) for the helper-only commit was cancelled by the workflow's normal cancel-in-progress behavior when the test commit arrived. CI #74 (`51219452645`) completed successfully for regression-test commit `5ed20f619c35b9c63f748106d5b13041c2b5c871`: new resource-identity tests, PowerShell validation, Windows Configure, Build, and CTest all passed. Windows Actions artifact: ID `17614619676`, 33,060,259 bytes, SHA-256 `c905f31ba97ea5a2b47e2edf202490f248d29850fac6ee11f693ebb82415af19`. It is an Actions artifact only; no public Release was created.
- The first user-side raw extraction is still valid; only the helper failed at TOC parsing. Reuse the existing `$rawRoot` instead of repeating the extraction, provided the same PowerShell session is still open. Do not ask for ISO or extracted resources to be attached.

User reran the corrected local helper against the already-created raw extraction. Final result:

- `AUDIT_COMPLETE: YES`; `AUDIT_RESULT: ALL_SELECTED_RESOURCES_BYTE_IDENTICAL`.
- 929 selected source resources and 929 Zohar raw files.
- Chain 0: 748 selected resources; chain 1: 92; chain 2: 89.
- Byte-identical: 929; differing: 0; missing from Zohar: 0; raw-only: 0; ARX read/decode errors: 0; duplicate ISO paths: 0; duplicate raw paths: 0; expected exact resources missing from ISO: 0; empty patterns: 0.
- The manifest covers the 17 fixed data-table resources, terminal `*.uml` pages, guide `event*.txt`, and scene `*.evt` containers. It does not cover the full ISO filesystem or image/texture/audio/video assets; do not overstate the result as proof that every asset in the game is preserved.
- This conclusively closes the byte-preservation question for the selected text/data and scene-event resources. No reintegration, translation generation, ISO rewrite, or ZPK rebuild is justified for these 929 files.

Next:
1. Expand the preservation audit to Xenosaga I's translated images/textures and other non-text assets, based on a verified ISO/format manifest and Zohar's actual raw extraction paths. Keep the comparison byte-level where the output is expected to be lossless; document any format conversions separately.
2. Keep the current local helper and user extraction outputs local. Do not ask for uploads or attach game data.
3. Do not build/install a ZPK or modify the ISO until remaining asset coverage and runtime behavior are understood and the user approves.

### 23/12/2026 — auditoria visual: correção ARX validada; discrepância de title.jpg isolada

#### Correção do leitor de recursos e CI #81

A primeira auditoria visual local encontrou que o auditor Python estava expandindo toda entrada cujo bit da TOC indicava compactação. Isso divergia do runtime de Episode I: o jogo só expande o conteúdo quando o cabeçalho tem a assinatura `ARX\\0` e o DWORD de flags em `+0x0C` é zero. Quando essa condição não é satisfeita, os bytes armazenados são o conteúdo real, mesmo com o bit de compactação da TOC ligado.

- `tools/translation/x1_resource_identity_audit.py` agora aplica exatamente essa condição antes de chamar o decoder ARX.
- Os testes cobrem payload XTX bruto com bit packed, cabeçalho ARX com flags diferentes de zero e cabeçalho ARX válido; também garantem que o decoder só seja chamado no último caso.
- Commits dessa correção/testes: `8221cda6f84ea16e7ac4d297cdffbefc99f4ced9`, `2e520003d0e0eded97a51a2de677ed97900c0f03`, `f9feaba761c9212de7bdf42ad75f003dc7405dd6` e `93d76692a6fb8db81379a4b801009e2ec87c0510`. O último é o HEAD de código antes desta atualização documental.
- CI #81, run `51308433776`, commit `93d76692a6fb8db81379a4b801009e2ec87c0510`: **success**. Testes Python, verificação PowerShell 5.1, Configure, Build e CTest passaram. CTest selecionou 11 testes: 9 passaram, 2 foram ignorados (`test_text_forms` e `test_zr_image_replace_default`), zero falhas.
- Artefato de teste Windows x86-64: `zohar-windows-x86_64`, ID `17653455854`, 33.060.129 bytes, SHA-256 `d8ee1ee9cb75fa6e8e672e253047e0b13dc2c18b25811d977aac24194c7f0f04`. A etapa de Release pública foi ignorada; este é apenas um artefato do GitHub Actions.

#### Primeiro resultado da auditoria visual local — parcial, não é um fechamento

A execução do auditor `--visual` na extração local que já existia encontrou:
- 4.006 entradas visuais selecionadas na ISO e 3.748 arquivos brutos na pasta do Zohar.
- 3.746 entradas byte-identical na primeira leitura, uma diferença real registrada e 258 ausências na pasta extraída.
- A única diferença registrada foi `data/title.jpg`: ISO com 27.089 bytes, SHA-256 `a6b8cce7fb1ae0532e296d0125b417c7d3d1e7a6f48b4f14cd4ad5186bd225ee`; arquivo extraído do main pack com 26.910 bytes, SHA-256 `24e43f943d06bc1b222373cdea3a112a7a0ea2b605bbfb7806e658f42e612cfe`.
- O erro inicial em `data/char/citi/bar_m.xtx` não era evidência de corrupção: a entrada tem o bit packed na TOC, mas seu payload não passa pelo teste ARX do jogo. O auditor foi corrigido para preservar esses bytes sem tentar decodificá-los.
- A extração em lote terminou antecipadamente com falha ao escrever `data/simajiri/esd/utso0071.esd`. Uma extração isolada desse mesmo ESD funcionou depois. Portanto, as 258 ausências não podem ser tratadas como arquivos perdidos do main pack.
- Confirmações pontuais via `zmod info --pack main.zpk`: `data/char/citi/baba_a.xtx` existe no pacote (131.152 bytes, 9 imagens); `data/carddata/Atype_4.lex` existe com A maiúsculo (1.024 bytes), enquanto a variante minúscula não existe. A falha anterior para `baba_a.xtx` era ausência na extração parcial, não no pacote.

#### Interpretação do manifesto — ressalva importante

O usuário extraiu `.manifest` do `main.zpk`. Os valores de `boot_hash` e `directory_hash_0..2` coincidem com `zconv identify` na ISO atual:
- boot: `5894e83a663455b3c6b0db8dcdf35343`;
- diretórios: `68dd065345a5da2d439f81c56c447765`, `854b0e142201c196454155040dfb67f9`, `05dcb4ce4bbc32ecce0fdf2e2fbd4f18`.

Isso confirma o mesmo programa e a mesma estrutura/hash das três TOCs, **não** a identidade byte a byte de todos os conteúdos dos arquivos. O manifesto não guarda hashes de payload por arquivo e informa `data_set = "unknown"`. Logo, não descarta que o `main.zpk` tenha sido criado com outra cópia da mesma edição/estrutura do disco ou antes de uma alteração localizada na ISO. Não registrar que a igualdade do manifesto prova que o conteúdo do pacote veio exatamente dos bytes atuais da ISO.

A inspeção de `games/x1/convert/x1_convert.cpp` mostra que arquivos sem bit packed são copiados em fluxo para o main pack, sem transformação específica de JPEG. `data/title.jpg` aparece na listagem da ISO como não compactado. A discrepância continua sem causa comprovada e deve ser diagnosticada antes de qualquer reconstrução.

#### Próximas ações locais

1. Fazer uma comparação independente e pontual de `data/title.jpg`: exportar a entrada do main pack diretamente com `zconv entry`, ler a entrada da ISO pelo `ChainReader` do extrator e comparar apenas tamanho/SHA-256/igualdade — sem imprimir nem enviar bytes. Isso separa erro da extração bruta, erro do parser e conteúdo diferente no pacote.
2. Depois de resolver essa diferença, completar a extração visual reutilizando a pasta temporária existente; `zmod extract` verifica hash e mantém arquivos já corretos, então não é necessário apagar ou refazer os 3.748 arquivos já gravados. A extração só estará completa se o processo terminar com sucesso.
3. Rodar novamente `x1_resource_identity_audit.py --visual` e investigar somente discrepâncias efetivamente confirmadas. Não declarar preservação total dos assets até o resultado final estar completo.

Nenhuma ISO ou entrada do jogo foi alterada; nenhum ZPK foi reconstruído ou instalado; nenhum recurso protegido foi enviado ao GitHub. A branch continua em `work/ptbr-compat`; não houve mudança em `main`/upstream, merge, rebase, force-push ou Release pública.


### 23/12/2026 — discrepância de title.jpg confirmada; retomada insegura do main pack corrigida; CI #83 aprovado

#### Comparação independente de data/title.jpg

O usuário fez duas leituras independentes da mesma entrada, sem alterar a ISO ou o pacote:

- Na ISO atual, o ChainReader encontrou uma única entrada na chain 0, não compactada, com 27.089 bytes. SHA-256: a6b8cce7fb1ae0532e296d0125b417c7d3d1e7a6f48b4f14cd4ad5186bd225ee.
- No main.zpk, zconv entry exportou 26.910 bytes. SHA-256: 24e43f943d06bc1b222373cdea3a112a7a0ea2b605bbfb7806e658f42e612cfe.
- A extração raw anterior tem exatamente os mesmos 26.910 bytes/hash exportados por zconv entry; portanto, a diferença está realmente no conteúdo da entrada armazenada no main pack, não no auditor ou na extração raw.
- Comparação byte a byte: 21.866 bytes diferentes na região comum; primeira divergência no offset 4.914; a ISO tem 179 bytes adicionais no final.

O manifesto de main.zpk continua coincidindo com os hashes de boot e das três TOCs da ISO, mas isso não comprova igualdade dos payloads individuais. Assim, a discrepância de title.jpg é real, embora a causa histórica exata ainda não esteja provada.

#### Linha do tempo — indício, não prova

O usuário informou os timestamps:

- ISO: última gravação em 21/12/2026 01:47:30.
- main.zpk: criação em 20/12/2026 13:42:47 e última gravação em 21/12/2026 06:23:04.

Uma conversão iniciada a partir de uma versão anterior da ISO e finalizada depois de uma alteração local é uma hipótese compatível com essa cronologia. Um .part antigo retomado e renomeado ao final também é plausível. Timestamps de criação/modificação, sem journal histórico preservado, não provam qual arquivo foi lido em cada momento nem que esse foi o caminho específico de data/title.jpg.

#### Falha real encontrada no mecanismo de retomada

A inspeção de games/x1/convert/x1_convert.cpp e base/services/fs/zpk.cpp identificou uma falha independente e relevante: a retomada do main.zpk.part pulava entradas já registradas no journal apenas porque o caminho existia. A identidade da conversão era baseada no boot e nos hashes das TOCs; uma alteração localizada no payload podia manter esses hashes iguais. Portanto, um temporário iniciado com uma versão de conteúdo poderia misturar entradas antigas com entradas da ISO atual.

Correção implementada:

- Commit 0576917cb87d2a4101b1016bc60aba327a568801: adiciona zpk_writer_has_content(), indexa entradas retomadas e valida tamanho + hash de conteúdo XXH3-128 antes de permitir que sejam reaproveitadas.
- O conversor calcula o hash dos mesmos bytes lógicos que seriam escritos no pack. Para recursos ARX, segue o mesmo reconhecimento do runtime de Episode I; entradas packed que não são ARX continuam sendo tratadas como bytes brutos. Arquivos não compactados são processados em blocos para evitar alocações grandes.
- Se o conteúdo de qualquer entrada retomada não corresponder à ISO atual, ou a contagem de caminhos não bater, o conversor aborta e remove somente o .part e o .journal, reabre uma conversão limpa e reescreve as entradas. O main.zpk final existente não é removido durante essa validação.
- Uma conversão nova, sem retomada, não paga esse custo adicional de leitura/hash; a validação completa só ocorre no caminho de retomada.
- A comparação ARX preserva a mesma semântica de past_end=0 já usada pelo conversor, inclusive para streams Undub que dependem de zeros no último setor.

#### Teste de regressão e CI

- O teste sintético cria um disco, interrompe a primeira conversão depois de duas entradas e altera o conteúdo de font1.tex no archive sem mudar os hashes das TOCs. Ao retomar com o disco alterado, exige zero entradas reaproveitadas, reescrita das seis entradas e presença dos novos bytes no pack final. O caso de retomada sem mudanças continua coberto.
- A primeira CI após a implementação, #82 (51358783095), falhou no setup do teste porque a pasta out_changed não existia; o conversor não chegou a abrir o temporário. Isso não foi uma falha de compilação nem evidência de defeito no writer.
- Commit 5fce64e87f6dd44293ca940e714c3178a41a3685 corrige a criação dessa pasta e mantém a semântica ARX idêntica à do conversor.
- CI [#83](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51361941765), run 51361941765, commit 5fce64e87f6dd44293ca940e714c3178a41a3685: **success**. Windows x86_64 Configure e Build passaram; o teste test_x1_convert passou; CTest selecionou 11 testes, com 9 aprovados, 2 ignorados (test_text_forms e test_zr_image_replace_default) e zero falhas; o empacotamento e upload do artefato passaram.
- Artefato Actions zohar-windows-x86_64: ID 17676210742, 33.066.516 bytes, SHA-256 4dcae4ad5ad6e965f6db3cc237aa61c6f7d64b571fe54a7e2b614405e843bdf9. A job de Release pública foi ignorada. Nenhuma Release foi criada.

#### Estado e próxima etapa

- A correção da retomada está compilada e aprovada pelos testes sintéticos/CI, mas ainda não foi exercitada numa retomada real com a ISO local do usuário.
- A divergência de data/title.jpg permanece aberta. A falha de retomada identificada é uma explicação plausível para mistura de conteúdo em uma conversão anterior, não uma prova de que foi exatamente o que aconteceu com esse JPEG.
- Antes de reconstruir qualquer pack, preparar um caminho isolado de conversão para preservar o main.zpk atualmente instalado e confirmar os argumentos/efeitos do CLI. Comparar o novo title.jpg com a entrada atual da ISO e só então avaliar a auditoria visual completa.
- Não executar nova conversão automaticamente, não sobrescrever o pacote atual, não alterar a ISO, não instalar pack, não publicar Release e não incluir recursos protegidos no repositório ou em artefatos.



### 23/12/2026 — extração visual resiliente e preparação da conversão isolada (CI #88 concluída)

#### Novo modo de extração com continuação controlada

Commits de código em `work/ptbr-compat`:

- `ea2deb7049cb5497267462a5b7ab364ff6c04129` — adiciona a opção `zmod extract --keep-going` e os motivos de erro para a cópia de arquivos inteiros.
- `1447fd5bcec9ee7058ca2e198ccb4df6040d9084` — amplia o tratamento para formas, imagens/twins, membros de containers, tabelas e falha ao dividir um container; evita duplicar mensagens e identifica o resumo como `processed` quando houve falha.
- `92eb7d0750164ee9cdfc51140c6ce7a9ac364016` — ajusta os testes sintéticos para bloquear deliberadamente o primeiro destino visitado e verificar a continuação para o próximo arquivo e para imagens independentes do mesmo recurso.

Comportamento pretendido:

- Sem `--keep-going`, a extração continua parando na primeira falha, preservando o comportamento padrão.
- Com `--keep-going`, tenta continuar as demais saídas possíveis, lista os erros no final e retorna status 1 se a extração ficou incompleta. Não declara uma extração parcial como sucesso.
- O erro da cópia bruta de um recurso não deve impedir a tentativa de exportar uma forma editável ou imagem/twin independente desse mesmo recurso.
- A mensagem de erro de arquivo agora identifica o caminho e a etapa geral que falhou (abertura, criação do diretório, abertura/escrita/leitura/flush do temporário ou rename). Para as imagens/twins e outras exportações especializadas, o motivo permanece no nível do caminho/operação.

Arquivos de documentação atualizados:
- `docs/x1/conversion.md`: explica a validação de tamanho lógico e XXH3-128 de cada entrada retomada, o reinício limpo quando o journal diverge e a preservação do pack final existente.
- `docs/guide/getting-started.md`: descreve a retomada segura e o uso de uma pasta de destino nova no `zconv convert`.
- `docs/guide/data-packs-and-tools.md`: documenta `--keep-going`, os erros no final e status não zero para extração incompleta.

#### Histórico de validação desta alteração

- CI #86, run `51401825852`, compilou, mas falhou em `test_zmod_tool`: o teste assumiu incorretamente a ordem de enumeração dos caminhos e colocou o conflito no segundo arquivo, depois de o primeiro já ter sido extraído. O log mostrou que o arquivo de saída bloqueado falhou por `Access is denied`; não foi falha de compilação nem defeito confirmado no modo de continuação.
- CI #87, run `51404861371`, foi cancelada pelo workflow quando o commit seguinte foi enviado.
- CI #88, run `51404931944`, para o commit de código `92eb7d0750164ee9cdfc51140c6ce7a9ac364016`, foi posteriormente consultada até o estado final: **success**. Windows x86_64 Configure/Build passaram; os cinco testes Python passaram; a validação PowerShell 5.1 passou; CTest concluiu com 10 aprovados, 2 ignorados (`test_text_forms`, `test_zr_image_replace_default`) e zero falhas. `test_zmod_tool` passou, incluindo a regressão `--keep-going`. A job de Release foi `skipped`; artefato Actions `17694361587` (`zohar-windows-x86_64`, 33.070.861 bytes, SHA-256 `e68b4554f490e1a68366cd1ae4f121348933e632617c9dbedd88f73d95f73fbc`). A observação intermediária de Build em andamento neste checkpoint foi supersedida pelo resultado final; a alteração de continuação da extração está validada pela CI #88.
- As verificações Python de bridge, adapter, auditorias agregadas, manifests e imagens UML passaram nesta execução; a checagem do script PowerShell 5.1 também passou. Isso não substitui Configure, Build e CTest.
- O commit documental deste checkpoint não altera a seleção da CI: `.github/workflows/ci.yml` ignora mudanças apenas em `PROJECT_HANDOFF.md`, `PROJECT_CONTEXT.md` e `docs/**`.

#### Conversão real isolada — preparação, ainda sem execução local

- `zconv convert <ISO> <output-folder>` cria a pasta de destino e escreve os packs nela; portanto, a próxima conversão de validação pode ser feita em um diretório novo, sem sobrescrever `%APPDATA%\\zohar\\data\\x1\\main.zpk`.
- `zmod` recebe `--pack <output-folder>\\main.zpk` e procura o `render.zpk` ao lado do pack principal. Assim, a extração/auditoria local posterior poderá apontar para o par isolado recém-convertido.
- Nenhuma conversão real foi iniciada neste bloco. A ISO, o `main.zpk` e o `render.zpk` atualmente instalados permanecem intocados; nenhum pack foi criado, instalado ou substituído.

#### Próxima sequência

1. Concluído: CI #88 foi confirmada como `success`, com 10 CTest aprovados, 2 ignorados e zero falhas; artefato registrado acima e Release ignorada.
2. A validação final de código é a CI #92 (run `51418267505`), que contém o manifesto visual, os testes, o novo runner e a checagem PowerShell 5.1. Confirmar essa execução, incluindo build e CTest, antes de executar o script no PC.
3. Com a CI #92 verde, executar a conversão para pasta temporária nova, extração visual com `--keep-going` apontando para o `main.zpk` isolado e auditoria de identidade/UML-JPEG. Investigar apenas erros e diferenças reais, incluindo `data/title.jpg` se reaparecer.
4. Não sobrescrever o pacote ativo, alterar a ISO, gerar/instalar ZPK, nem interpretar falhas parciais como preservação confirmada.

Nenhuma ISO, fonte local ou pack instalado foi alterado. Nenhum conteúdo protegido, imagem, texto extraído, CSV, recurso binário ou relatório local foi enviado ao repositório/CI. Não houve alteração em `main` ou upstream, merge, rebase, force-push ou publicação de Release.


### 23/12/2026 — visual audit now includes terminal pages and all standalone JPEGs; isolated runner added (CI pending)

#### Reconfirmed baseline before the next local run

- Branch HEAD before this checkpoint: `95be61554b25f5d39972a476c3aa1f5ea3ccab3e`; the helper, tests, CI workflow and new runner are in the four commits listed below.
- CI #88 / run `51404931944` completed successfully for the prior code commit `92eb7d0750164ee9cdfc51140c6ce7a9ac364016`. Windows x86_64 build and selected CTest set: 10 tests passed, 2 skipped (`test_text_forms`, `test_zr_image_replace_default`), zero failed. `test_zmod_tool` passed, including the `--keep-going` regression. The five Python audit/test steps and the PowerShell 5.1 Casino diagnostic check passed.
- Actions artifact: `zohar-windows-x86_64`, ID `17694361587`, 33,070,861 bytes, SHA-256 `e68b4554f490e1a68366cd1ae4f121348933e632617c9dbedd88f73d95f73fbc`. Release job skipped; no public Release.

#### Commits and changes

- `472d822f1020aa1bb6ccd17dfede56b3e4eb3ffd` — expand the visual resource manifest with all terminal UML page files and standalone `jpg/jpeg` resources; add the JSON manifest CLI.
- `5c6ca0843d3ba470d25a72bfedf79e7d81a234bc` — test UML/JPEG path selection, ensure movies remain excluded, and test JSON manifest output.
- `ca43ef1d9862c5da0c222dc523668ea185d6d190` — add a PowerShell 5.1 parser and safety-marker check for the local runner to CI.
- `95be61554b25f5d39972a476c3aa1f5ea3ccab3e` — add `tools/translation/x1_visual_preservation_audit.ps1`, the isolated local runner.

The runner checks the ISO, executables, extractor modules and available disk space (16 GB minimum by default); refuses to reuse an existing work directory; converts into a fresh folder using `zconv convert`; confirms `main.zpk` and `render.zpk`; extracts the helper's JSON visual manifest from the new `main.zpk` via `zmod --raw --keep-going`; and runs the byte-identity and UML/JPEG metadata audits. It retains local logs and partial output on any failure. It never points at the installed `%APPDATA%\\zohar\\data\\x1` and never makes/installs a mod pack.

#### Validation state at this update

- GitHub Actions run **#92** (`51418267505`) for runner commit `95be61554b25f5d39972a476c3aa1f5ea3ccab3e` is confirmed **success**. The five Python checks and both PowerShell 5.1 checks passed; Windows x86_64 Configure/Build passed; CTest selected 12 tests (10 passed, 2 skipped: `test_text_forms` and `test_zr_image_replace_default`, zero failures); archive generation and Actions artifact upload passed. The public Release job was `skipped`. Artifact ID `17699739297`, 33,071,018 bytes, SHA-256 `216e055fefcf899b1a59d26a67b01970fdec406ac3723ae8ca84bd27fa0a4ff7`.
- The script and helper have been reviewed against `zconv convert`, `zmod extract --raw --keep-going`, the main/render pack flow and the UML/JPEG audit schema; no user-side conversion was launched. This code review is not a substitute for CI or the local ISO run.
- The previous local 929-resource identity result remains valid only for its earlier text/data/scene manifest. No visual-source identity result has been obtained yet.
- The installed `main.zpk` / `render.zpk`, the user's ISO and earlier extraction remain untouched. No ISO, game resource, image, text, pack or extracted game data was committed.

#### Next action

1. #92 is complete and green. The next code validation is #94 (`51436557189`) for the optional `.jpeg` pattern handling added after #92. Run #93 (`51436549413`) was cancelled by the subsequent test commit; do not count it as validation.
2. After #94 passes, run `x1_visual_preservation_audit.ps1` locally with the verified fork build's `zconv.exe` and `zmod.exe`, the existing Episode I ISO and the known Xenosaga1PythonExtractor folder. Use a new work folder with sufficient space; do not overwrite or point at `%APPDATA%\\zohar\\data\\x1`.
3. Review aggregate counts, discrepancy paths, sizes and hashes only. Investigate any confirmed differences separately; full-motion movies remain a separate future audit. Do not build/install a mod pack, modify the ISO, or infer that byte identity alone proves correct runtime rendering.


### 23/12/2026 — CI #92 passed; optional JPEG extension false-negative prevented

- Final run #92 / Actions run `51418267505`, commit `95be61554b25f5d39972a476c3aa1f5ea3ccab3e`: **success**. Windows x86_64 Configure and Build passed. All five Python audit/tests passed, including the expanded visual manifest and UML image audit. Both PowerShell 5.1 script checks passed. CTest selected 12 tests: 10 passed, 2 skipped (`test_text_forms`, `test_zr_image_replace_default`), zero failures. The synthetic `test_zmod_tool` was among the passed tests. Archive generation and Actions artifact upload passed; public Release job was `skipped`.
- Artifact: `zohar-windows-x86_64`, ID `17699739297`, 33,071,018 bytes, SHA-256 `216e055fefcf899b1a59d26a67b01970fdec406ac3723ae8ca84bd27fa0a4ff7`. Artifact only; no public Release.
- Code review found a potential audit false-negative: the helper counted every unmatched wildcard as required, while `**.jpeg` is only an alternate extension. Its absence could reject a valid ISO containing only `.jpg` files. The helper now marks `**.jpeg` explicitly optional, still selects and compares any such files when present, reports absence separately, and retains all other visual manifest patterns as required. A synthetic regression test verifies that missing optional `.jpeg` is tolerated while missing required `.xtx` remains an error condition.
- This optional-pattern correction is a post-CI #92 code change and therefore requires its own GitHub Actions validation. CI #93 (`51436549413`) was cancelled after the next push. CI #94 (`51436557189`) contains the final helper/test changes; its Python visual manifest test and PowerShell 5.1 runner check have passed, while Configure was still in progress and Build/CTest/artifact were pending at the last poll. Do not use the local runner until #94 completes successfully.
- No user-side conversion was executed. ISO, active `main.zpk` / `render.zpk`, and local extraction remain unchanged. No game data, images, text or packs were committed.

Next:
1. Confirm the final result of CI #94 (`51436557189`), including Python tests, PowerShell checks, Windows build and CTest.
2. After it passes, the local isolated visual runner can be used with the already-documented ISO path, extractor path and the verified fork Windows build artifact. Keep the output in a new temporary work folder; do not point it at the active AppData game folder.
3. Analyze only counts, paths, sizes and hashes. Movie containers remain a separate future audit; byte identity alone does not prove rendered visual correctness.


### 23/12/2026 — CI #94 passed; package inspected; ready for local Episode I visual audit

#### Final CI result

- GitHub Actions run **#94** (51436557189) validated code commit 44b19a4639224cb9b0857d38f5bc306cc68d1162 on work/ptbr-compat: **success**.
- All five Python audit/regression steps passed, including the visual resource manifest, optional JPEG-pattern regression and embedded UML image audit.
- Both PowerShell 5.1 checks passed, including parser/safety-marker validation of tools/translation/x1_visual_preservation_audit.ps1.
- Windows x86_64 Configure and Build passed.
- CTest selected 12 tests: **10 passed, 2 skipped, 0 failed**. Skipped: test_text_forms and test_zr_image_replace_default. test_zmod_tool passed, including the --keep-going regression.
- Release archive generation and artifact upload passed. The separate public Release job was **skipped**; no public release was created.

#### Artifact #94 inspected

- Actions artifact: zohar-windows-x86_64, ID 17706889190, 33,070,894 bytes, SHA-256 d56bb25ab3808a8d4241805e18d2dcf1d60acc8c4673e86ddb2fad2bf68ebc16. Expiration: 2027-03-23.
- The downloaded outer ZIP passed integrity validation and contains the inner zohar-0.4.2-windows-x86_64.zip. The inner ZIP also passed integrity validation and contains 91 entries under the single root folder zohar-0.4.2-windows-x86_64/.
- zohar.exe, zconv.exe, and zmod.exe were confirmed as PE AMD64 (0x8664) executables.
- Package recomplauncher.json declares Project Zohar PT-BR (Local), repository mYagoSec/project-zohar-ptbr, and starts zohar.exe zohar. This verifies the local RecompLauncher manifest in the artifact; it does not publish the project in a public catalog.
- Executable SHA-256: zohar.exe 455de8147543f9e395b4fbe74041a0109efe1f27567d4ecbc5f25cbd7247b939; zconv.exe 833edd15f354d2e22c099cf48194342872e4ab4245e53bbec8fd899b7bf8ff87; zmod.exe c5287afa9e014998ee9021e5c7a320cd7e8469bd1a25de92ac995ddf7c262e8c.

#### Optional JPEG correction validated

- The visual identity helper treats only **.jpeg** as an optional manifest pattern because it is an alternate extension; its absence is informational and does not invalidate an ISO that uses .jpg. A present .jpeg is still selected and byte-compared.
- Required visual resource groups remain required; absence of **.xtx** remains a review/error condition. The regression tests for both cases passed in #94.

#### Branch and local-data safety

- At this checkpoint, main...work/ptbr-compat remains **279 commits ahead, 0 behind**, with the original merge base edad942ec37448c0740d9e282a8aaea24f88583e. No merge, rebase, force-push, upstream write, main-branch write or public Release was performed.
- The Episode I ISO, installed %APPDATA%\zohar\data\x1\main.zpk / render.zpk, and previous extraction remain untouched. No local visual conversion or audit has been run yet. No game assets, images, text, ISO or extracted resources were uploaded or committed.

#### Next action — local visual preservation audit

1. On the user's Windows PC, update the existing clone from origin/work/ptbr-compat only if its working tree is clean, then extract the #94 Actions artifact. The artifact download is a ZIP wrapper containing another ZIP; extract the outer archive first and then the inner package archive.
2. Use the #94 zconv.exe and zmod.exe with the already-documented Episode I ISO path and C:\Users\Yago\Xenosaga1PythonExtractor.
3. Run tools\translation\x1_visual_preservation_audit.ps1 using a brand-new work directory with at least 16 GB free. The runner converts into a separate temporary folder, extracts the visual manifest from that new main.zpk with --raw --keep-going, and runs byte-identity plus UML/JPEG structure audits.
4. Do not point the runner at %APPDATA%\zohar\data\x1; do not overwrite the active packs, change the ISO, or build/install a ZPK in this step. Review aggregate counts, discrepancy paths, sizes and hashes only. Keep all extracted game data and reports local.
5. If the audit is not clean, report only the final summary, error messages and discrepancy paths. Do not upload ISO files, packs, images, or extracted game resources.

The visual audit is still a pending local validation gate. Passing byte identity and JPEG/UML structure checks will establish source preservation for the selected visual resources, not prove that every image is rendered correctly in-game. Full-motion movie containers remain a separate future audit.


### 23/12/2026 — local visual audit blocked by PowerShell native stderr handling; runner hardened

#### First local attempt (not a conversion verdict)

- The user launched the CI #94 local audit wrapper. It correctly fell back to the immutable fork snapshot because Git was not installed/on PATH, downloaded source commit \`355ae06f3a872914cf00cb6e068cc48846addd76\`, verified the CI #94 artifact SHA-256 and all three executable hashes, and selected the Episode I ISO plus the known extractor folder.
- The nested visual runner created a new isolated work root at \`C:\\Users\\Yago\\AppData\\Local\\Temp\\zohar-x1-visual-ci94-d8e9c397989b4a628e5846b0908b619c\` and reached the \`zconv.exe convert\` invocation.
- Windows PowerShell 5.1 raised \`NativeCommandError\` while the runner merged native stderr into the PowerShell error pipeline under \`$ErrorActionPreference = "Stop"\`. The script stopped before saving the \`zconv\` log or reading \`$LASTEXITCODE\`. Consequently, the actual native exit code and converter diagnostic are **unknown**; this is not evidence of a bad ISO or a failed conversion.
- No installed \`%APPDATA%\\zohar\\data\\x1\` packs were read or modified, no ZPK was installed or built, and the ISO was not changed. The temporary work root and partial output were left in place intentionally. Do not reuse that folder for another run.

#### Runner correction and validation

- Replaced direct PowerShell native-command invocation / \`2>&1\` capture with a \`System.Diagnostics.Process\` wrapper that quotes Windows arguments, reads stdout and stderr asynchronously and separately, preserves the true process exit code, and writes both streams to logs before handling failure.
- Added a diagnostic formatter so a real \`zconv\`, \`zmod\`, or Python failure includes the last useful native output in the console while keeping the complete log locally.
- Added \`-SelfTestNativeProcess\`. It launches child Windows PowerShell processes which write to both streams and exit with codes 0 and 7. The self-test verifies separate stdout/stderr capture and exact exit-code preservation.
- The first CI attempt exposed only a mismatched static marker for the self-test parameter; that workflow assertion was corrected. The code path itself had already parsed.
- GitHub Actions run **#99** (\`51493344179\`) for the corrected workflow commit \`a8889ab5369ca3989ee140a4e10c594fd2021732\` has passed all five Python checks and both PowerShell checks, including the new native-process self-test. Windows dependency installation passed; Configure/Build/CTest and archive generation are still pending at the time of this checkpoint.
- No new public Release is intended. Do not ask the user to rerun the local audit until #99 completes successfully and the replacement launcher script points at this validated snapshot.

#### Next action

1. Finish monitoring CI #99 through Windows build, CTest and artifact steps.
2. Provide a replacement PowerShell wrapper with UTF-8 BOM (the first wrapper displayed Portuguese diagnostic text with mojibake in Windows PowerShell 5.1). It must download immutable source commit \`a8889ab5369ca3989ee140a4e10c594fd2021732\`, verify the native-process self-test markers, and continue using the already verified CI #94 artifact without requiring Git installation.
3. Rerun with a new work directory only. Preserve the old failed temporary folder until the new attempt provides a complete conversion log; afterward it can be removed if disk space is needed.
4. If \`zconv\` returns a genuine nonzero exit code with the new runner, inspect its captured stderr/stdout and exact local log before changing converter logic or blaming the ISO. Keep all game data local.

No game assets, ISO, packs, images, text, or extracted resources were sent to GitHub/CI. \`main\`, upstream, the installed packages, and the active game data remain untouched.


### 24/12/2026 — CI #99 passed; PowerShell native-process fix validated; v2 local launcher ready

#### Final CI #99 result

- GitHub Actions run #99 (`51493344179`) completed with **success** for source/workflow commit `a8889ab5369ca3989ee140a4e10c594fd2021732` on `work/ptbr-compat`.
- All five Python audit/regression checks passed.
- Both Windows PowerShell 5.1 checks passed. The visual runner's new `-SelfTestNativeProcess` was executed, not merely parsed: child PowerShell processes wrote distinct markers to stdout and stderr while returning exit codes 0 and 7; both streams and exact exit codes were captured correctly.
- Windows dependency setup, CMake Configure, full Build, selected CTest suite, release-archive generation and artifact upload all passed.
- CTest selected 12 tests: **10 passed, 2 skipped, 0 failed**. Skipped: `test_text_forms`, `test_zr_image_replace_default`. `test_zmod_tool` passed.
- Separate public Release job was **skipped**; no public Release was created.
- CI #99 Actions artifact: `zohar-windows-x86_64`, ID `17730577938`, 33,071,006 bytes, SHA-256 `1876288af71d5ad4434554e1a52f890d29d87273f040e2d1e6db971ecbe4568e`, expiration 2027-03-24.

#### What is now validated and what remains local

- The fix for native stdout/stderr capture and exit-code handling is validated in Windows PowerShell 5.1. The original local run stopped at the shell's native-command error pipeline before revealing the converter's real exit code; the ISO has not been diagnosed as bad.
- The v2 local launcher uses source snapshot commit `a8889ab5369ca3989ee140a4e10c594fd2021732` and the previously inspected CI #94 Windows package, verifies the package SHA-256 and each executable's hash, then runs the isolated visual audit with the corrected runner.
- CI #94 executable artifacts remain the intended package input for this launcher: the later CI #99 changes are limited to PowerShell audit orchestration and CI checks; the Windows x64 application sources/package payload were not changed by this fix. The #94 package hashes remain pinned in the launcher.
- The old temporary directory from the first attempt (`C:\Users\Yago\AppData\Local\Temp\zohar-x1-visual-ci94-d8e9c397989b4a628e5846b0908b619c`) is incomplete and must not be reused. Preserve it until the next run produces a complete conversion log; it can be removed later if disk space is needed.
- The next v2 attempt creates a new unique work directory, downloads only source/documentation from the fork if local Git cannot be safely used, and keeps ISO, generated packs, raw extraction and audit logs local. It does not use or change `%APPDATA%\zohar\data\x1` and does not create/install a mod pack.
- The user's already-downloaded artifact should remain named `zohar-windows-x86_64-ci94.zip` in `%USERPROFILE%\Downloads`; the v2 wrapper expects that exact default path. The wrapper itself should be saved as `run-zohar-x1-visual-audit-ci94-v2.ps1`.

#### Next local action

Run from Windows PowerShell 5.1 after saving the v2 wrapper and confirming the CI #94 artifact ZIP is still in Downloads:

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\run-zohar-x1-visual-audit-ci94-v2.ps1"

The wrapper extracts both ZIP layers automatically, verifies all pinned hashes, obtains the exact v2 source snapshot, and runs the audit in a fresh temporary work root with the runner's default 16 GB free-space guard. No administrator elevation is required. Do not manually extract or rename the artifact; do not rerun the old `fixed.ps1` wrapper.

If the corrected `zconv` returns a genuine nonzero code, the console and `logs\zconv-convert.log` will now include stdout/stderr and its actual exit code. Send only the final console summary/error and log paths, not ISO files, packs, images, or extracted game resources.

No game assets, ISO, packs, images, text or extracted resources were uploaded or committed. `main`, upstream, installed packages and active game data remain untouched.

### 24/12/2026 — source conversion passed; JSON visual manifest flattening fixed (CI pending)

#### Second user-side attempt: precise result

- The v2 wrapper correctly fell back to immutable source snapshot `a8889ab5369ca3989ee140a4e10c594fd2021732`, verified the CI #94 artifact and all pinned executable hashes, and started a new isolated work root: `C:\Users\Yago\AppData\Local\Temp\zohar-x1-visual-ci94-e68cd3e0e5d9478f8717f2d30505d049`.
- `zconv convert` completed with exit code 0 and produced the expected isolated `main.zpk` / `render.zpk`.
- `zmod extract` returned exit 0 but created no `visual-raw\files`; the identity audit therefore reported `AUDIT_ERROR: Expected zmod --raw output folder not found`. UML reported 0/0 because no raw files existed. This is a failed/incomplete audit, not a resource identity result and not evidence of an ISO problem.
- The console showed `Extracting 1 groups` even though `VISUAL_RESOURCE_PATTERNS` contains 15 independent entries. Root cause: the PowerShell 5.1 `ConvertFrom-Json` pipeline wrapped the top-level JSON array as one pipeline object; the `@(...)` capture kept one nested object, so the native `zmod` invocation received one aggregate argument instead of 15 separate glob arguments. It matched no source paths and returned success for an empty selection.
- The ISO was not altered. No installed `%APPDATA%\zohar\data\x1` packs were read or changed, and no mod pack was created or installed. Preserve the failed work root until a later successful audit; do not rerun into it.

#### Correction in the fork

- Added `Read-VisualPatternManifest`, which parses the JSON and explicitly iterates each array entry into a `List[string]` before returning a string array.
- The runner now refuses to continue unless exactly 15 independent visual patterns are loaded, saves the exact patterns locally to `logs\visual-patterns.txt`, and passes the flattened arguments separately to `zmod`.
- After extraction, the runner now requires `visual-raw\files` to exist and to contain at least one file. An empty selection can no longer be mistaken for a successful extraction/audit even when `zmod` itself returns exit 0.
- The PowerShell 5.1 self-test now parses a synthetic JSON array with three distinct patterns and verifies order and count, in addition to the existing stdout/stderr and exit-code tests. CI asserts the marker for this new test.
- Runner fix commit: `91a0304cd0c9b7f02d9b99e42e64a55d3435db5b`. Workflow/self-test commit: `94bb4655f28b6eab94e36c13220b330e20cc5908`.
- GitHub Actions run **#101** (`51510102885`) is validating this change on Windows. Python tests have started/passed through the initial setup; PowerShell manifest self-test, Windows build, CTest and artifact steps are pending at this checkpoint.

#### Next action

1. Finish CI #101; do not ask the user to rerun until the PowerShell 5.1 JSON-array self-test and the full Windows build/CTest pass.
2. Prepare a v3 wrapper pinning immutable source commit `94bb4655f28b6eab94e36c13220b330e20cc5908`, retaining the existing verified CI #94 package and adding checks for `Read-VisualPatternManifest`, `VISUAL_PATTERN_MANIFEST_SELF_TEST`, the exact 15-pattern guard and non-empty raw extraction guard.
3. The next attempt must use another new work directory. On success, review only aggregate resource counts, differences, path names, sizes and hashes. No ISO, packs, images, raw assets or extracted game text may be uploaded.

The first and second local attempts both left the original ISO and active installed packs untouched. Neither attempt produced a visual identity result. The local `929/929` result remains restricted to the earlier text/data/scene manifest and does not validate visual resources.

### 24/12/2026 — third local visual audit attempt stopped while saving the conversion log; recovery guard added

#### CI #101 final result (supersedes its earlier pending note)

- GitHub Actions run #101 (`51510102885`) for commit `94bb4655f28b6eab94e36c13220b330e20cc5908`: **success**.
- All five Python audit/regression checks and both PowerShell 5.1 checks passed, including native stdout/stderr/exit-code capture and expansion of the 15 visual manifest patterns.
- Windows dependency setup, CMake Configure, full Build, and the selected CTest suite passed. CTest: **10 passed, 2 skipped, 0 failed**; skipped `test_text_forms` and `test_zr_image_replace_default`.
- Archive generation and artifact upload passed. Artifact `zohar-windows-x86_64`, ID `17736753278`, 33,071,094 bytes, SHA-256 `7d644f7d7daefaed7f6e9b19adfc3c2b264844fbf2c2b77b7a591b28ae7df7d3`. Public Release job was skipped.

#### Third user-side attempt: exact result

- The user ran `run-zohar-x1-visual-audit-ci94-v3.ps1`. It downloaded immutable source commit `94bb4655f28b6eab94e36c13220b330e20cc5908`, verified the #94 package and executable hashes, and passed both local self-tests: native process capture and 15-pattern JSON expansion.
- The runner created a new work root: `C:\Users\Yago\AppData\Local\Temp\zohar-x1-visual-ci94-a93b8b962a2b439d98ee42ceb558af74`, then invoked `zconv convert`.
- `Save-ProcessLog` failed with `DirectoryNotFoundException` while attempting to write `logs\zconv-convert.log`, because the log parent directory was no longer present at write time. The runner aborted before recording/handling the converter exit code or checking the expected output packs. Therefore the actual conversion result is **unknown**: this is neither a confirmed conversion failure nor a successful conversion/audit, and it is not evidence that the ISO is invalid.
- The exact reason the previously initialized `logs` directory was absent at write time remains undetermined. Preserve this temporary work root for diagnostics; do not reuse it.
- The user's ISO and installed `%APPDATA%\zohar\data\x1\main.zpk` / `render.zpk` were not modified. No mod pack was created or installed. No game assets, ISO, packs, images, extracted resources or reports were uploaded.

#### Recovery implemented in the fork

- Commit `28047497e42036b488a6ef5fce5cb199b05e12fd`: `Save-ProcessLog` now normalizes the complete log path, recreates its parent directory immediately before writing, verifies the directory exists, and only then calls `WriteAllText`.
- The runner's `-SelfTestNativeProcess` now creates a synthetic nested log path whose parent directories do not exist, calls `Save-ProcessLog`, verifies the file and all stdout/stderr/exit-code markers, and removes the synthetic test directory afterward.
- Commit `f75b76ccec836b0a26673da4d7678ace43004141` updates CI to require the new `PROCESS_LOG_DIRECTORY_SELF_TEST: PASS` marker in Windows PowerShell 5.1.
- CI #102 (`51521560774`) was cancelled by the subsequent push; do not count it as validation.
- CI #103 (`51521575119`) is validating commit `f75b76ccec836b0a26673da4d7678ace43004141`. At this handoff update, all five Python checks, both PowerShell checks (including the new missing-directory test), Windows dependency setup and movie-library restore have passed; CMake Configure is still in progress. Do not request another local run until #103 completes Configure, Build, CTest and artifact generation successfully.

#### Branch and data safety

- `main...work/ptbr-compat` remains **292 commits ahead, 0 behind**, merge base `edad942ec37448c0740d9e282a8aaea24f88583e`. No merge, rebase, force-push, main-branch write, upstream write or public Release was performed.
- All previous failed/incomplete visual audit folders remain separate from the installed game. Keep all ISO conversion, ZPK files, raw extraction and detailed reports local. Do not point any tool at `%APPDATA%\zohar\data\x1`.

#### Next action

1. Finish CI #103 and verify its full Windows build, CTest and artifact steps. Do not treat the passing PowerShell step alone as full CI completion.
2. After #103 succeeds, update the local launcher to a v4 wrapper pinned to the final validated source snapshot. Continue using the already verified CI #94 Windows package (the intervening changes affect only local audit orchestration and CI checks); verify all executable hashes and the new log-directory self-test before starting the ISO audit.
3. The next local attempt must use a new work root. Review only aggregate counts, discrepancy paths, sizes, hashes and error messages. Never upload the ISO, packs, images, raw assets, extracted game text or local audit reports.

Neither the 929/929 earlier text/data/scene identity result nor any of the three incomplete visual attempts establishes visual-resource identity. A clean visual audit must still be completed, and byte identity/structural validation alone will not prove in-game rendering correctness.

### 24/12/2026 — CI #103 passed; missing log-directory recovery validated; v4 local runner prepared

#### Final CI #103 result

- GitHub Actions run **#103** (`51521575119`) completed with **success** for code/workflow commit `f75b76ccec836b0a26673da4d7678ace43004141` on `work/ptbr-compat`.
- All five Python audit/regression checks passed, including the X1 resource identity manifest and UML/JPEG audit.
- Both Windows PowerShell 5.1 checks passed. The isolated visual runner self-test now also creates a nested log path whose parent directories are absent, calls `Save-ProcessLog`, verifies the saved exit-code/stdout/stderr markers, and cleans up the probe directory. The workflow requires the `PROCESS_LOG_DIRECTORY_SELF_TEST: PASS` marker, so the new scenario was executed rather than merely parsed.
- Windows dependency setup and movie-library restore passed; CMake Configure and full Windows x86_64 Build passed.
- CTest selected 12 tests: **10 passed, 2 skipped, 0 failed**. Skipped: `test_text_forms` and `test_zr_image_replace_default`. The synthetic disc-converter test passed.
- Release archive generation and Actions artifact upload passed. The separate public Release job was **skipped**; no public release was created.
- CI #103 artifact: `zohar-windows-x86_64`, ID `17741714850`, 33,070,877 bytes, SHA-256 `d17dcd20ffaaab8842bc1f2b45c730cf27019dbf10566a710da097a2445b1022`, expires 2027-03-24.

#### Scope of the validated correction

- The code changes after CI #101 are limited to `tools/translation/x1_visual_preservation_audit.ps1`, `.github/workflows/ci.yml`, and this handoff document. There are no application source or binary behavior changes in those commits.
- Therefore the already inspected CI #94 Windows application package remains suitable for the local audit runner. The launcher continues to verify the #94 outer ZIP SHA-256 and all three executable hashes before using `zconv.exe` and `zmod.exe`; the newer #103 Actions artifact is recorded above but is not required as a second download.
- The log recovery correction is now validated by an actual Windows PowerShell 5.1 execution in CI. The user's last local attempt is still classified as conversion outcome unknown because the earlier runner stopped before saving the log and checking the converter exit code.

#### v4 launcher prepared

- Local helper prepared as `run-zohar-x1-visual-audit-ci94-v4.ps1`; it is not a game package and is not committed to the repository.
- It pins immutable source snapshot `28c9242b48f72d8e812f7cb59fc80e287b60b086`, which contains the exact code validated by CI #103 plus the latest handoff record. The only commit after validated source/workflow commit `f75b76ccec836b0a26673da4d7678ace43004141` changes `PROJECT_HANDOFF.md` only.
- Before starting the local ISO audit, v4 verifies the required runner markers, verifies the handoff checkpoint and optional `.jpeg` correction, runs all three local self-tests (native process capture, independent visual manifest patterns, and missing log-directory recreation), then checks the existing CI #94 artifact and executable SHA-256 hashes.
- v4 creates a unique work root with a `ci94-v4` prefix. It does not touch the ISO, does not use or modify `%APPDATA%\zohar\data\x1`, does not create/install a mod pack, and does not upload local game data.

#### Next local action

1. The code/CI validation gate is now complete. The user can download `run-zohar-x1-visual-audit-ci94-v4.ps1` and execute the exact PowerShell command provided with it from Windows PowerShell 5.1.
2. Keep `zohar-windows-x86_64-ci94.zip` in `%USERPROFILE%\Downloads` with its existing name; do not download or rename another package for this step.
3. The next attempt will use a fresh unique temporary folder. Preserve the three earlier incomplete attempt folders; do not rerun into them or delete them as part of this audit.
4. Review only the console summary, log paths, aggregate resource counts, discrepancy paths, sizes and hashes. Never upload the ISO, packs, images, raw files, extracted game text or local audit reports.

The selected visual-source byte-identity and UML/JPEG structural audit is still pending on the user's actual ISO. The CI result validates the runner and application build; it does not establish visual identity or correct in-game rendering.

### 24/12/2026 — v4 local launcher passed all checks but was blocked by the 16 GB free-space guard

#### Fourth user-side attempt: exact result

- The user ran `run-zohar-x1-visual-audit-ci94-v4.ps1`. The immutable source snapshot `3fab3df0ebae7c95766883b27777fc92667cd863` downloaded successfully; all three Windows PowerShell 5.1 self-tests passed (native process capture, 15-pattern JSON expansion, and missing log-directory recreation). The CI #94 artifact and all three executable hashes also verified successfully.
- The audit runner's preflight then reported only **15.8 GB available on C:** against its default **16 GB minimum**. The check occurs before it creates the audit work root and before `zconv convert`; therefore conversion did not start, and there is no new conversion result, extraction result or visual identity result from this attempt.
- The wrapper printed a prospective work-root path (`C:\Users\Yago\AppData\Local\Temp\zohar-x1-visual-ci94-v4-24eafd510a49494db6257a04932744cf`) and its generic outer error mentioned preserved partial output. However, the runner performs the space check before creating that directory, so this path is nominal and should not be treated as a folder containing audit output. Source snapshot and package staging folders were created separately under `%TEMP%`.
- The ISO and installed `%APPDATA%\zohar\data\x1\main.zpk` / `render.zpk` remain untouched. No mod pack was created or installed, and no game content was uploaded.

#### v5 local launcher prepared

- Local helper prepared as `run-zohar-x1-visual-audit-ci94-v5.ps1`; it is not a game package and is not committed to the repository.
- It keeps the already validated immutable source snapshot `3fab3df0ebae7c95766883b27777fc92667cd863`, the verified CI #94 artifact and its pinned executable hashes. CI #103 (`51521575119`) validated the runner implementation and full Windows build; later repository changes remain documentation-only.
- v5 accepts `-WorkRootParent` to place all temporary source/package staging and the audit output on a selected volume. It checks that volume's capacity **before** downloading or extracting anything. It requires the runner's configured free-space minimum plus a 1 GB staging reserve (17 GB by default), so the nested runner still sees at least 16 GB after staging. It forwards `-MinimumFreeSpaceGB` to the validated runner.
- The wrapper now reports accurately whether the audit work directory was created. It no longer claims that output was preserved when the space guard stopped execution before creating the work root. On a fully successful audit, disposable source/package staging is removed; the actual audit output remains in the work root. Failed staging is retained for diagnosis.

#### Next local action

1. Do not run v4 again. The user can either free at least **2 GB** on C: and run v5 with its default `%TEMP%` destination, or choose another available volume with at least **17 GB free** by passing an appropriate `-WorkRootParent` path (for example `D:\Temp`, only if that drive/path exists and has sufficient free space).
2. Keep `zohar-windows-x86_64-ci94.zip` in `%USERPROFILE%\Downloads` under the same name. No fresh program artifact download is needed.
3. The v5 run must be performed only after its early capacity check passes. Preserve the three earlier incomplete audit attempts; the v4 nominal work-root path did not reach conversion and should not be mistaken for another partial conversion.
4. Review only console summary, logs, aggregate counts, discrepancy paths, sizes and hashes. Never upload ISO, packs, images, raw assets, extracted game text or local audit reports.

The selected visual-source byte-identity and UML/JPEG structural audit remains pending on the actual local ISO. The fourth attempt establishes only that all runner/package integrity checks pass and that C: currently has insufficient space for the safety policy.

### 24/12/2026 — v6 local visual audit completed byte-identity comparison; UML/JPEG diagnostics require triage

#### Fourth local audit execution (v6 runner)

- The user launched `run-zohar-x1-visual-audit-ci94-v6.ps1` successfully. The pinned source snapshot `3fab3df0ebae7c95766883b27777fc92667cd863` downloaded; all three local PowerShell 5.1 self-tests passed; CI #94 package and executable SHA-256 checks passed.
- `zconv convert` returned exit 0 and produced the isolated `main.zpk` and `render.zpk`. `zmod extract` received all 15 independent manifest patterns, returned exit 0 and extracted **20,778 raw visual files**.
- The Python visual source identity comparison returned `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL`. This is a positive result for every resource selected by the 15-pattern visual manifest: the ISO source files and files extracted from the newly converted Zohar main pack were byte-identical. It does not cover excluded resource classes, notably full-motion movie content, and does not by itself prove runtime rendering.
- The metadata-only UML/JPEG audit returned exit 0 but reported: **326/326 UML pages valid**, **191/347 nonzero picture references parsed as valid JPEGs**, and **156 issues**. The runner therefore correctly returned overall exit 1. The issue breakdown has not yet been inspected; do not conclude the 156 findings are confirmed broken images or damage in the ISO. Potential parser/model false positives must be ruled out against the issue types and a few paths/offsets.

#### Automatic cleanup and retained diagnostics

- v6 removed the large `converted` directory, the `visual-raw` tree (including all 20,778 extracted files), and its source/package staging folder. The user's console confirmed each cleanup action. No 7.4 GB extraction or pack tree should remain under this attempt.
- The small metadata report and logs remain at `C:\Users\Yago\AppData\Local\Temp\zohar-x1-visual-ci94-v6-9bdb238bca17449b9dd4ab280178714c\logs`.
- Key local report: `uml-image-ledger.json`; process logs include `zconv-convert.log`, `visual-manifest.log`, `zmod-extract.log`, `visual-identity-audit.log`, and `uml-image-audit.stderr.txt`. Only the JSON ledger and log summaries are needed for the next step; do not upload or share images, packs or raw game files.
- The ISO and installed `%APPDATA%\zohar\data\x1\main.zpk` / `render.zpk` were not modified. No mod pack was generated or installed. No game data was uploaded.

#### Next action — metadata-only triage, no new conversion

1. Do not rerun v6, v5, or any conversion. Do not repeat the 20,778-file extraction. The valuable byte-identity result is already established for selected visual source files.
2. Read only the retained `uml-image-ledger.json` locally and send back a compact summary: problem counts grouped by exact `problem` text, plus the first 20 issue records (`file`, `slot`, `offset`, `problem`) and any standalone JPEG errors. These fields contain metadata, not page text or pixel bytes.
3. Determine whether the 156 findings are due to a wrong UML slot/offset interpretation, JPEG parser limitations, genuinely malformed embedded JPEGs, or standalone JPEG failures. Compare findings to the original UML data layout and known resource conventions before changing the audit's pass criteria.
4. If the issue set is a parser false positive, fix and regression-test the metadata audit without rebuilding/re-extracting the game. If the findings are real, document exactly which paths/slots are affected and investigate only those resources in a targeted, local, disk-conscious step. Preserve the passing byte-identity result as an independent success.

The selected visual-source byte-identity gate is **passed**. The UML/JPEG structural gate is **not yet passed or classified**. Full-motion movie containers remain outside this audit scope.

### 24/12/2026 — UML/JPEG report triage: runtime marker semantics reviewed; direct-ISO offset diagnostic prepared

#### Findings from the user's metadata report

- The user confirmed the large v6 directories were removed: both `converted` and `visual-raw` are absent. The retained metadata ledger reports 326/326 valid UML page headers, 347 nonzero picture-table references, 191 references parsed as JPEGs, and 156 findings: 146 `JPEG SOI marker missing at referenced offset`, 9 `JPEG end marker is missing`, and 1 `invalid JPEG marker sequence before scan`. Thirteen standalone JPEGs were found and none generated standalone-image errors.
- The current UML implementation defines the table at byte offset 32 with eight 8-byte entries (`u32 dataOffset`, `u16 originX`, `u16 originY`) in a 96-byte header. The game port passes `file + table[i].dataOffset` directly to `jpeg_size()` and `x1_xglJpegDecode()`. `jpeg_size()` requires the JPEG SOI marker (`FF D8`) at precisely that location. Therefore the 146 missing-SOI findings are not yet cleared as parser false positives: the exact pointer interpretation used by the current port itself would reject those entries unless a systematic alternative offset/layout is established.
- The runtime JPEG decoder's `StartOfScan()` scans entropy data and returns the next non-stuffed marker after decoding the expected MCU grid. The outer decoder stops when that returned marker is either `EOI` or `RST0`. The metadata audit currently requires `FF D9`, so its 9 `JPEG end marker is missing` findings may be false positives for game-accepted `RST0` termination; they must be checked against their final marker after scan, not blanket-accepted.
- This repository's upstream `OpokXeno/project-zohar` currently contains the same UML table and JPEG decoder implementation; no upstream changes were made. The investigation is limited to read-only source inspection.

#### New low-footprint local diagnostic

- Prepared `/mnt/data/zohar-x1-uml-offset-diagnostic.py` as a user-run helper with defaults for the already-known Episode I ISO and `C:\Users\Yago\Xenosaga1PythonExtractor` path.
- The script reads only `data/umn/*.uml` entries directly from the local ISO via the existing extractor modules, using the same TOC filler recognition and ARX unpacking rules as `x1_resource_identity_audit.py`. It does not run `zconv`, `zmod`, create a raw extraction, save any resource bytes, render/decode pixels, or print page text.
- Its metadata-only report counts SOI signatures exactly at offsets, tests candidate fixed displacements around each pointer, reports nearest SOI deltas and 4-byte signature classes for the 146 suspicious cases, and records JPEG scan terminator/restart-marker information for entries that do start with SOI. The small JSON report is written to Downloads by default.
- The script passed Python syntax checks, synthetic EOI/RST0 marker checks, and an end-to-end mock ISO/extractor test where a JPEG was placed at a known +16 byte displacement. This proves the diagnostic's basic plumbing, not the format of the user's ISO.

#### Next action

1. Do not run another v6/v5 conversion or visual extraction. Run the new offset diagnostic only; it reads the 326 UML source files directly from the ISO in memory and writes only a small metadata JSON to Downloads.
2. Inspect aggregate SOI candidate-delta counts. A strong common displacement would point to a table/pointer-base assumption that needs careful validation against runtime code; scattered/no offsets would mean those table entries may not be JPEG streams or have another per-entry representation.
3. For the 9 images without EOI, inspect `terminal_marker`, `last_restart_marker`, `restart_markers`, and `bytes_after_last_restart_to_limit`; only count a finding as acceptable for the port when the actual post-scan marker is consistent with the decoder's EOI/RST0 termination behavior.
4. Preserve the independent success `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL`. Do not downgrade or repeat it while investigating UML metadata. No mod pack may be built/installed until the UML format and visual runtime interpretation are understood.

The visual source byte-identity audit is **passed**. The UML/JPEG audit has **unclassified findings**, not a confirmed list of 156 broken images. The next step is a metadata-only read of ISO UML pages, with no large temporary extraction.


### 24/12/2026 — ISO UML offset diagnostic completed; candidate JPEG headers need structural tracing

#### Direct-ISO metadata result from the user

- The user ran `zohar-x1-uml-offset-diagnostic.py` against the known local Episode I ISO. It read **326 UML pages** and found **347 nonzero picture references**.
- **201/347** table offsets point exactly at `FF D8`; **146/347** do not.
- The nearest SOI displacements for the 146 non-exact entries are variable rather than a common base correction: the most frequent deltas include +1 (13 references), +4 (13), +5 (12), +2 (9), +6 (9), +3 (9), +8 (8), +11 (8), and -1 (8). Examples include page `0001.uml` at +1, `0002.uml` at +8, `0005.uml` at -13, `0012.uml` at +2, and `0030.uml` at +32.
- The most common four-byte signatures at non-SOI offsets include `00000000` (46), `00FFD8FF` (13), `000000FF` (8), `D8FFE000` (8), and `0000FFD8` (7). The presence of a nearby SOI alone does not prove it is the referenced picture; each candidate must be parsed through its frame and scan headers before any offset rule is considered.
- For the 201 exact-SOI entries, the new script reported 191 `invalid-segment-length` outcomes and 10 `EOI` outcomes; it reported no detected restart markers. This is not yet a classification of 191 broken JPEGs. The new diagnostic walks markers through the SOS header, while the port's `jpeg_size()` stops once it finds a SOF frame header, so the two checks are not equivalent. The precise marker and offset where the deeper parse fails must be recorded.
- The result does **not** support a single global offset adjustment for all 146 references. It also does not yet establish whether those references are non-JPEG payloads, pointers into a wrapped/offset image stream, or incorrect assumptions in the current UML interpretation.
- The previous suggestion that EOI-less images might terminate at RST0 remains unverified: this offset diagnostic found no restart markers because most exact-SOI streams failed its deeper header walk before reaching SOS. Do not mark any EOI-less image as valid on that assumption.

#### Follow-up metadata-only helper prepared locally

- Prepared `/mnt/data/zohar-x1-uml-header-trace.py`; it is a local diagnostic helper and has **not** been committed to GitHub.
- It reads only `data/umn/*.uml` directly from the local ISO through the existing extractor modules. It does not run `zconv` or `zmod`, create converted packs or extracted assets, render/decode pixels, save images, or print page text.
- For exact-SOI references, it records the JPEG marker sequence and segment lengths through SOS, SOF dimensions, and the first non-stuffed marker/restart markers in the scan. For non-exact offsets, it searches SOI candidates within ±64 bytes and only labels a nearby candidate structurally valid if its header reaches SOS; it records the candidate's relative displacement and dimensions.
- It writes a small metadata JSON to Downloads by default: `zohar-x1-uml-header-trace.json`. The script passed Python syntax/CLI checks and synthetic header/SOS/RST0/EOI self-tests. These tests validate the diagnostic logic, not the user's ISO contents.

#### Next action

1. Run the new header-trace helper only; do not repeat v6, convert packs, or extract the 20,778 visual files again.
2. Review the marker traces at the first failing segment and whether the 146 non-exact references have nearby candidates that parse all the way through SOS. This will distinguish real table-pointer/payload conventions from isolated SOI byte coincidences.
3. Do not change `tya_uml.c`, JPEG decoder behavior, audit pass criteria, or image offsets until these traces establish a repeatable rule. Any later runtime correction must be scoped to the fork and receive focused tests.
4. Preserve the independent result `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL`; the selected visual-source identity gate remains passed. The UML pointer/decoder structural gate remains **unclassified**.

No game resources, ISO, converted packs, images, extracted assets, or local diagnostic reports were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` path remains untouched.


### 24/12/2026 — UML header trace separated 31 nearby JPEGs from 115 unresolved pointers; pointer map prepared

#### User-run header trace result

- The user ran the local `zohar-x1-uml-header-trace.py` against the Episode I ISO. Its built-in self-test passed; it read **326 UML pages / 347 references** and saved only a small metadata JSON in Downloads.
- Reference classification:
  - **200** exact offsets reached a structurally valid JPEG header through SOS.
  - **31** non-exact offsets had at least one nearby SOI (within ±64 bytes) whose header parsed through SOS.
  - **115** non-exact offsets had no structurally valid SOI candidate within ±64 bytes.
  - **1** exact-SOI offset (page `data/umn/0079.uml`, slot 0, offset `0xE60`) did not reach SOS; its trace was APP0 length 16, APP13 length 1198 and APP2 length 3160 before an invalid pre-SOS marker sequence.
- The 31 structurally valid nearby candidates have varying displacements (including -13, -1, +1, +3, +4, +5, +6, +8 and +11). Examples show matching 48x48 icons and larger page images, but this is not a consistent fixed correction. A nearby valid JPEG is evidence for a candidate, not proof that it belongs to that table slot.
- The 200 exact-SOI streams have 191 EOI markers and **9 with no non-stuffed marker before the UML page boundary**. No restart marker was reported in these nine. This corrects the earlier speculative possibility that the nine simply terminate at RST0: current metadata does not support that. The nine still need targeted boundary review because the game decoder decodes a known MCU grid then searches for a following marker; the script's page-bounded scan is not proof of runtime failure by itself.
- The invalid page 0079 trace may be a marker format/segment handling discrepancy or a genuinely unusual resource. Do not count it as corrupt until a targeted parse determines the exact failing byte position and whether there is a frame/scan marker later in the page.
- No uniform offset-base correction is supported. Do not change `tya_uml.c`, runtime JPEG parsing or audit pass criteria based on this result alone.

#### Next low-footprint diagnostic prepared locally

- Prepared `/mnt/data/zohar-x1-uml-pointer-map.py`; it is **local only**, not committed to GitHub.
- It reuses the already downloaded `zohar-x1-uml-header-trace.py` in the same folder and the user's local extractor modules. Keep both scripts side by side in Downloads.
- It maps all structurally valid SOI/SOS streams in each page and reports, for every table pointer, the nearest valid JPEG before/after (across the whole page, not only ±64), whether the offset falls inside another fully bounded JPEG, and an 8-byte metadata signature. It also records each no-marker stream's remaining bytes to the next SOI/page boundary and restart-marker count.
- It does not run `zconv` or `zmod`, does not create packs or extraction trees, does not render/decode pixels, and does not save or print page text or image payloads. It writes only `zohar-x1-uml-pointer-map.json` to Downloads.
- Checks passed locally in the preparation environment: Python bytecode compilation, CLI help, synthetic next-SOI boundary self-test, and synthetic UML page/table pointer self-test. These are tooling checks only, not an audit of the user's ISO.

#### Next action

1. Save `zohar-x1-uml-pointer-map.py` beside the existing `zohar-x1-uml-header-trace.py` in Downloads.
2. Run from PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-pointer-map.py"
   ```
3. Inspect nearest valid JPEG distance buckets for the 115 unresolved pointers, any offsets found inside another JPEG stream, and the nine no-marker stream boundaries. Only then decide whether the unresolved table entries are non-JPEG data, a second layout convention, malformed resource references, or audit limitations.
4. Do not repeat the v6 conversion or 20,778-file extraction. Preserve `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL`; that independent selected visual-source identity gate remains passed.

No ISO, game data, packs, images, extracted assets or diagnostic JSON was uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — Pointer-map v1 invalidated; JPEG segment-boundary bug fixed in local v2

#### User result and diagnosis

- The user ran local `zohar-x1-uml-pointer-map.py`. Its self-test passed and it read 326 pages / 347 table references, but the script crashed during its final console detail list with `NameError: name 'no_near' is not defined`. The JSON had already been written before this print-time exception.
- More importantly, the printed structural counts from v1 are **not valid for classification**. The v1 helper treated the next raw byte sequence `FF D8` as a JPEG boundary *before parsing the previous JPEG header*. JPEG APP/other segment payloads may contain those bytes as ordinary payload. The parser must use each segment's declared length to skip payload; an arbitrary raw SOI occurrence cannot truncate the header.
- This incorrect boundary rule explains why v1 downgraded 191 direct references from the prior, page-bounded trace's 200 valid SOS headers to `segment-exceeds-page`, and why its 332 raw candidate SOIs / 347 EOI conclusions cannot be treated as true image counts. V1 also scanned entropy to the next raw SOI, which could produce false stream boundaries or borrow a later EOI. Its output is superseded; do not make code or audit decisions from those counts.
- The `NameError` itself is a separate console reporting bug. It happened after the report was written and after all aggregate output. It is fixed in the replacement helper.

#### Corrected local helper v2

- Prepared `/mnt/data/zohar-x1-uml-pointer-map-v2.py`; it is **local only**, not committed to GitHub.
- Header parsing now always uses the UML page boundary and the JPEG parser's own segment-length walking. A raw `FF D8` inside APP payload no longer truncates a preceding header.
- For entropy scanning, the next exact table-referenced SOI is used as a stronger boundary (or page end if there is no later table-referenced start), preventing a candidate image from borrowing a later table image's EOI.
- Raw SOI candidates that fall within a directly table-referenced JPEG interval are excluded from the unreferenced-candidate list. Unresolved table pointers are compared against unreferenced structural candidates, not against already assigned table images.
- Replaced the undefined `no_near` print variable with a local list built from the report states. Console output is generated only after the JSON report is saved.
- The new helper passed Python bytecode compilation, CLI help, module import and synthetic self-tests. The self-test places a raw `FF D8` pair inside an APP payload, verifies the real JPEG header still reaches SOS, verifies a pointer into that known stream is identified as such, and confirms the embedded marker is not counted as a separate valid candidate. These are script tests only, not findings about the user's ISO.

#### Next action

1. Download `zohar-x1-uml-pointer-map-v2.py` and save it beside the already downloaded `zohar-x1-uml-header-trace.py` in Downloads.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-pointer-map-v2.py"
   ```
3. Review the new page-bounded header states, direct-reference intervals, nearby and distant *unreferenced* candidates, and candidate terminal markers. Do not compare its counts to the v1 totals as if they were measuring the same thing; v1's SOI-boundary assumption was invalid.
4. No conversion, re-extraction, pack generation, install, or runtime source edit is authorized by this metadata result. Preserve the independent `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL` pass.

No ISO, game assets, extracted resources, packs, images, or local report JSON was uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — Corrected UML pointer map v2 completed; 115 distant candidates and nine restart-terminated icons remain to classify

#### User-run v2 output

- The corrected local v2 script passed `POINTER_MAP_V2_SELF_TEST` and processed **326 UML pages / 347 table references**. It did not crash; its JSON was written locally to `%USERPROFILE%\\Downloads\\zohar-x1-uml-pointer-map-v2.json`.
- Reference states:
  - **200** `direct-jpeg-header-valid`: the table offset is an SOI and its JPEG header reaches SOS.
  - **31** `nearby-unreferenced-jpeg-candidate`: the exact pointer is not SOI, but an unreferenced SOI within ±64 bytes parses through SOS.
  - **115** `distant-unreferenced-jpeg-candidate`: no unreferenced structurally valid SOI within ±64; the nearest reported candidates are 257–512 bytes away (140 references) or 513–2048 bytes away (1 reference).
  - **1** `direct-soi-header-invalid`: `data/umn/0079.uml`, slot 0, offset `0xE60`.
- The 115 distant entries' first samples contain byte signatures ranging from zero padding and `FF D8` substrings to readable ASCII/text-like data; examples include `data/umn/0012.uml` slot 0 at `0x1400` and `data/umn/0030.uml` slot 0 at `0x1730`. A raw `FF D8` substring in an 8-byte signature is not enough to establish a JPEG header, and the nearest valid candidate several hundred bytes away is not automatically associated with that table entry.
- The map reports **373 structural SOI candidates** outside the interior of direct-reference intervals, with 364 EOI terminations and 9 no-marker cases. Treat 373 as candidate parses, not 373 distinct real images: raw SOI byte pairs can also occur inside unrelated data and the current algorithm does not construct a globally proven non-overlapping asset map for every unreferenced candidate.
- The nine no-marker candidates are all 48x48 icons at offset `0x190` in pages `0007`, `0064`, `0065`, `9026`, `9052`, `9083`, `9096`, `9144` and `9154`; each has **five restart markers**. This materially revives the possibility that a final RST0 is the marker at which the project's runtime decoder intentionally stops: `StartOfScan()` decodes the expected MCU grid and returns the next non-stuffed marker; the outer decoder explicitly stops at `RST0` or `EOI`. The map reports only per-marker counts, not their order/positions or the DRI restart interval, so this is plausible but not yet proven.
- The one direct-SOI invalid header (page 0079 slot 0) still needs a bounded marker-trace check. It must not be treated as corrupt merely from the first parse failure.

#### Important interpretation limits

- The corrected v2 removed the previous false boundary caused by raw `FF D8` inside APP payloads, and its self-test specifically exercises that case. It does not yet prove that every unreferenced candidate is a distinct JPEG or that a candidate hundreds of bytes from a table offset belongs to that slot.
- The 31 near candidates have varying signed offsets; there is no evidence for one global pointer correction. The 115 distant pointers are unresolved, not confirmed corrupt and not confirmed to be non-image data.
- The game runtime still passes `file + dataOffset` directly into `jpeg_size()` and `x1_xglJpegDecode()`; any eventual change needs an evidence-based, per-format mapping and tests rather than a blanket nearest-SOI fallback.

#### Next action

1. Read only the user's existing v2 metadata JSON to emit (a) the signed nearest-candidate delta histogram and a compact sample of distant references with their candidate dimensions/terminal, and (b) each of the nine 48x48 streams' restart-marker-name counts. No ISO re-read, conversion, extraction or new binary output is needed for this first follow-up.
2. If the restart-name counts are consistent with a final RST0, run one narrowly scoped metadata-only ISO trace for those nine icons to record DRI interval and the ordered RST sequence, verifying whether RST0 occurs exactly after the expected MCU grid. Only then classify their missing EOI as accepted by this runtime.
3. Investigate page 0079's single invalid header and the 115 distant pointers separately; preserve raw offsets, slot, marker traces and dimensions, and do not infer ownership from nearest-distance alone.
4. Preserve the independently passed `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL`. No conversion or 20,778-file extraction rerun is needed.

No ISO, game resources, converted packs, extracted assets, images or local JSON reports were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — Runtime JPEG termination semantics clarified; v2 report requires compact local readout

#### Additional source-code review

- A closer read of `games/x1/src/main/xgl_jpeg.c` corrects an earlier oversimplification: `StartOfScan()` decodes the MCU grid using the restart interval, then scans its local entropy pointer from the **start of scan data** for the first non-stuffed marker. It returns the pointer to that marker. The outer `x1_xglJpegDecode()` loop terminates on `RST0` or `EOI` (not on every RSTn).
- Therefore, a UML JPEG with no EOI can still be accepted by this exact runtime path if the first non-stuffed marker encountered by the post-scan search is `RST0`. The nine 48x48 images with five restart markers may follow this convention. The v2 report stores a frequency map of marker names, but not their order; no definitive classification is made until we confirm the first marker is RST0.
- The runtime's restart handling inside the MCU loop consumes restart markers at the configured DRI interval, without validating their sequence number. The outer marker search is a separate pass. Do not infer validity from restart count alone.

#### v2 metadata interpretation correction

- The console label `Candidatos JPEG estruturais fora de imagens diretamente referenciadas: 373` describes the total list of structural parses retained after excluding candidates strictly inside a direct-reference interval. It includes the direct-reference SOI entries themselves because the interval test is strict at its start boundary. The JSON field `unreferenced_structural_candidates` carries the actual count of starts not present in the table's direct SOI set; read that field before describing the number of unreferenced candidates.
- These are structural candidate parses, not a proven unique asset inventory: the v2 code can still find raw SOI signatures within unreferenced data and test them independently. Do not use 373 as a count of real unique images.

#### Next action — inspect the two existing small JSON reports, without another ISO pass

- Use the already generated `zohar-x1-uml-pointer-map-v2.json` and `zohar-x1-uml-header-trace.json` from Downloads.
- Emit the signed nearest-candidate delta histogram and a compact set of distant pointer rows (table offset, signature, nearest candidate delta/dimensions/terminal); list the nine no-marker images with the per-marker restart-name counts; and print the marker trace/failure offset for page `0079.uml` plus nearby raw SOI candidates that failed header parsing.
- This is a local metadata-only read of JSON created by previous runs. It does not reopen the ISO, call `zconv`/`zmod`, extract anything, create new files, or upload reports.
- If the nine images' marker counts include RST0, run one targeted metadata-only ordered-marker/DRI trace for those nine known page/offset pairs. Only call the missing-EOI finding acceptable for this runtime when the ordered scan proves the first non-stuffed marker is RST0.
- Keep the 115 distant references unresolved until a candidate association is demonstrated; candidate distance alone is not a pointer correction.

No game files, ISO, resources, packs, images or local JSON reports were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — v2 JSON readout confirms repeating 48x48 candidates; nine restart streams isolated for ordered DRI verification

#### User-provided readout of existing local JSON

- The user read the already generated `zohar-x1-uml-pointer-map-v2.json` and `zohar-x1-uml-header-trace.json` locally. No ISO read, extraction, conversion, or file mutation occurred during that PowerShell report.
- The pointer map contains **115 distant references** and **171 genuinely unreferenced structural candidates** (the prior console's 373 value was the broader candidate list outside direct-stream interiors, not the unreferenced-only count).
- Nearest-candidate distance buckets are tightly grouped: the first and most frequent deltas include +431 (9 references), +432 (9), +434 (9), +435 (9), +436 (8), +437 (7), +438 (7), +439 (6), +440 (6), +441 (6), +444 (6), +433 (6), etc. All displayed samples lie roughly +431 to +485 bytes from the table offset.
- All **40 displayed distant-pointer samples** are slot 0 and their nearest structural candidate is **48x48** with EOI. This is a strong repeating pattern, but it does not yet prove that the candidate is the image intended by that table entry or that all 115 references share the same slot/dimension; a slot/dimension aggregation is included in the next helper.
- The nearby raw SOI sequences for many distant entries repeatedly show APP0 length 16, APP13 length around 1186–1212, and APP2 length 3160, then fail before SOS. These are not valid JPEG header candidates under the current parser. This repeated marker layout should remain metadata-only until an exact data format explanation is found.
- The nine candidates without EOI are all 48x48 at offset `0x190`, one in each of pages `0007`, `0064`, `0065`, `9026`, `9052`, `9083`, `9096`, `9144`, and `9154`. Each marker frequency map contains one each of `RST0`, `RST1`, `RST2`, `RST3` and `RST4`. Because the map keeps only counts and not order or DRI, this does not alone prove runtime compatibility.
- Page `0079.uml` slot 0 remains the one direct-SOI header exception: offset `0xE60`, marker trace `FFE0(16), FFED(1198), FFE2(3160)`, failing at page offset 8062 before SOS. This is the same APP-marker pattern observed among the invalid nearby SOIs; still unclassified.

#### Targeted follow-up helper prepared locally

- Prepared `/mnt/data/zohar-x1-uml-targeted-followup.py`; it is **local only**, not committed to GitHub.
- It reads the existing pointer-map v2 JSON to report distant-reference counts by slot, nearest candidate dimensions and table origin coordinates. It then reads **only the nine known UML pages** from the ISO (not all 326) using the local extractor modules; it does not run `zconv` or `zmod`, create a raw extraction or pack, render/decode pixels, save image bytes, or print page text.
- For each 48x48 stream at `0x190`, it reports DRI restart interval, SOF marker and component sampling, MCU dimensions/grid/count, the ordered restart sequence, the first non-stuffed marker after SOS, and whether actual restart count matches the expected MCU grid. This specifically tests whether runtime `StartOfScan()` will return `RST0` after decoding the expected MCU sequence.
- The script passed Python compilation, CLI help, and a synthetic JPEG test with 48x48 4:2:2 sampling, DRI interval 3, 18 MCUs and ordered RST0–RST4; expected/actual restart count matched. This is tool validation only, not the user's ISO result.

#### Next action

1. Download `zohar-x1-uml-targeted-followup.py` and save it in Downloads beside `zohar-x1-uml-header-trace.py`; keep the existing `zohar-x1-uml-pointer-map-v2.json` there.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-targeted-followup.py"
   ```
3. Inspect whether all nine streams have first marker RST0, ordered RST0–RST4, and an MCU-grid-matching DRI restart count. Only if all conditions hold can these nine missing-EOI findings be classified as accepted by the current runtime path.
4. Use the same report's slot/origin/dimension groupings to decide whether the 115 distant candidates share a repeatable table convention. Do not apply +432 or another global correction: observed offsets vary and candidate association is still unproven.
5. Keep page 0079 and the 115 distant references unresolved until an explicit per-slot format rule is established. No application/runtime source changes, conversion, or re-extraction yet.

No ISO, game resources, packs, images, extracted assets, or local report JSON were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — Nine no-EOI UML icons confirmed runtime-compatible; 115 distant slot-0 pointers isolated for layout analysis

#### Targeted restart/MCU verification from the user

- The user ran zohar-x1-uml-targeted-followup.py; its self-test passed and its readout of the existing v2 JSON plus nine selected source UML pages completed without extracting assets or changing files.
- The 115 distant references are uniformly **slot 0**, **origin (0,0)**, and their nearest structurally valid candidates are all **48x48**. The 24 samples displayed have candidate deltas from +431 through +466 (the complete distribution from the previous metadata output spans roughly +431 to +485). Candidate starts are about 0x1B0–0x1F0 after the table pointer in these samples. Every displayed candidate ends with EOI.
- The v2 report contains **171** structural candidates genuinely absent from the set of direct-SOI table starts. The 115 distant table rows have matching nearest candidate records; they remain unresolved because distance does not prove ownership.
- The nine icon traces were fully reconciled:
  - SOF0, 48x48, component sampling 0x11/0x11/0x11 (4:4:4), MCU grid 6x6 = 36.
  - DRI interval 6, hence five restart markers expected between the six MCU groups.
  - Exactly five markers were present, ordered RST0, RST1, RST2, RST3, RST4.
  - First non-stuffed marker found by the project's StartOfScan() post-decode scan is RST0, and the outer x1_xglJpegDecode() loop explicitly terminates on RST0 or EOI.
- Therefore all nine no-marker-before-page-end cases are **runtime-compatible** with the currently inspected decoder: the scan ends at an accepted RST0 after the expected MCU grid. They must no longer count as broken JPEGs merely because the UML page has no EOI. The earlier speculation about RST0 was confirmed by DRI/MCU/order evidence.
- This classification applies only to those nine exact 48x48 stream instances, not to every JPEG missing EOI.

#### New targeted page-layout helper prepared locally

- Prepared /mnt/data/zohar-x1-uml-page-layout-audit.py; this helper is **local only**, not committed to GitHub.
- It reads the existing zohar-x1-uml-pointer-map-v2.json, then loads only the 115 page paths named by its distant-unreferenced-jpeg-candidate rows directly from the local ISO. It does not rerun the 326-page sweep, zconv/zmod, full extraction, pack generation, pixel decoding or runtime rendering.
- It reports metadata only: the first text NUL terminator after the 96-byte UML header, whether the table pointer is before/after it, distance from the text terminator to the candidate JPEG, all nonzero table slots and origins, candidate JPEG dimensions/length/SHA-256, and raw/structurally valid SOI signatures between table pointer and candidate. It never prints or writes page text or image bytes.
- This is designed to test whether the 115 pointers point into/near the text area while the associated-looking 48x48 image begins after a common text/data boundary, and whether the 115 icon candidates are duplicates or distinct.
- Preparation checks passed: Python bytecode compilation, CLI help, dynamic import of the existing header-trace helper, and a synthetic page/JPEG layout self-test. These validate helper mechanics, not the actual ISO analysis.

#### Next action

1. Save zohar-x1-uml-page-layout-audit.py in Downloads beside zohar-x1-uml-header-trace.py and the existing zohar-x1-uml-pointer-map-v2.json.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-page-layout-audit.py"
   ```
3. Review whether table offsets fall before the text terminator, whether the candidate JPEGs begin just after the first NUL/alignment, the candidate SHA-256 grouping, and whether SOIs occur in the pointer-to-candidate gap. These relationships may reveal a repeated per-page layout or an unrelated nearby icon.
4. Do not apply a +432 correction or change runtime source. Keep all 115 distant references and page 0079's exceptional header unclassified until a repeatable format rule is demonstrated.
5. Preserve the already passed selected visual-source identity result AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL. No repeat conversion or 20,778-file extraction is needed.

No ISO, game data, packs, images, extracted assets, or local JSON reports were uploaded. The active installed %APPDATA%\\zohar\\data\\x1 remains untouched.


### 24/12/2026 — Page-layout audit v1 stopped on a Python NameError; corrected v2 prepared and self-tested

#### User-side v1 failure

- The user ran `zohar-x1-uml-page-layout-audit.py`. Its synthetic `PAGE_LAYOUT_SELF_TEST: PASS` completed, but actual processing stopped at the record-list comprehension with `NameError: name 'path' is not defined`.
- The failure occurred after the helper loaded the selected 115 UML pages from the ISO into memory, but before it analyzed records or wrote the report. No converted packs, extracted trees, images, or local binary resources were created. The script did not alter the ISO or installed application data.
- The issue was in my script: the loop referenced `path` instead of deriving each page path from `ref["file"]`. The v1 result is incomplete and must not be used.

#### Corrected v2 prepared locally

- Prepared `/mnt/data/zohar-x1-uml-page-layout-audit-v2.py`; it is local only and has not been committed to GitHub.
- The record loop now derives `page_path = str(ref["file"])`, verifies that the selected page was loaded, and passes the exact `pages[page_path]` bytes and reference to `analyze_page()`.
- The synthetic self-test now also calls `analyze_page()` with a miniature UML header/table and a synthetic 48x48 JPEG, validating the table slot metadata, candidate location, dimensions, and actual page-path mapping. This specifically exercises the data handoff that failed in v1.
- The corrected script uses the existing helper's `read_source_entry()` for the selected ISO entries, preserving the same local ARX decode/filler handling path as the prior metadata diagnostics.
- The default output is now `zohar-x1-uml-page-layout-audit-v2.json`, and the embedded report schema/output label is version 2.
- Verified locally: Python bytecode compilation, CLI help, dynamic loading of the existing header-trace helper, full synthetic `analyze_page()` self-test, and CLI self-test all passed. These are script mechanics tests, not results about the user's ISO.

#### Next action

1. Download `zohar-x1-uml-page-layout-audit-v2.py` and save it in Downloads beside `zohar-x1-uml-header-trace.py` and the existing `zohar-x1-uml-pointer-map-v2.json`.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-page-layout-audit-v2.py"
   ```
3. The v2 run will read only the 115 selected UML pages and write only the small metadata report `zohar-x1-uml-page-layout-audit-v2.json`. It does not rerun the full 326-page sweep, run zconv/zmod, extract image bytes, or build/install a pack.
4. Review the text-terminator/candidate relationships, distinct candidate hashes, and SOI/header candidates in pointer-to-candidate gaps. Do not apply a global offset correction or change runtime source until the relationship is demonstrated.

The nine 48x48 streams at offset 0x190 remain independently classified as runtime-compatible: DRI=6, 6x6 MCU grid, exactly ordered RST0–RST4, with RST0 as the first post-scan marker. Preserve the selected visual-source identity pass. No ISO, game data, packs, images, extracted assets or local reports were uploaded; the active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — Page-layout v2 reveals candidate JPEGs near likely APP13 payload; nested-marker hypothesis prepared for verification

#### User-run page-layout v2 result

- The user ran `zohar-x1-uml-page-layout-audit-v2.py`; its full self-test passed, and it read only the **115 selected UML pages** directly from the ISO. It wrote the small metadata report `zohar-x1-uml-page-layout-audit-v2.json`.
- All **115** distant table entries are slot 0 with origin (0,0), and all associated nearest structural candidates are 48x48. Candidate JPEG lengths form four groups: 784 bytes (106 candidates), 757 bytes (7), 736 bytes (1), and 769 bytes (1); there are exactly **4 distinct candidate SHA-256 hashes**.
- The table pointer falls at or after the first text NUL in 105 cases and before it in 10. The candidate JPEG starts after the text terminator in all 115. For most ordinary message pages, the pointer is very close to the first text terminator; the candidate starts about 431–466 bytes after the pointer. Database pages 9000+ have much earlier first NULs, so candidate-minus-text-end can be larger; this confirms first NUL alone is not a universal asset boundary.
- There are **115 raw SOI signatures** in the gap from the table pointer to the valid 48x48 candidate, but **zero** structurally valid JPEG headers in those gaps. The invalid raw-SOI traces seen in the earlier header report repeatedly follow APP0 length 16, APP13 length around 1186–1212, and APP2 length 3160 before failing. One possible explanation is that the valid 48x48 JPEG candidate lies inside the declared APP13 payload of a nearby outer marker-like/JPEG wrapper. This is a hypothesis to test by computing exact segment byte ranges; it is not yet a proven UML format rule.
- Because each of the 115 references has a raw SOI in its gap and the nearest raw header repeatedly has APP13 around 1.2 KiB, the candidate's displacement (~0.43–0.49 KiB from the table pointer) is plausibly inside that APP13 segment. If confirmed, the current audit's SOI scan is finding nested JPEG previews inside application metadata, not necessarily an independent top-level image at the table offset.
- Four unique candidate hashes suggest the 115 candidate JPEGs may represent a small repeated set of icons/previews rather than 115 unique images. Group membership has not yet been expanded to filenames, so do not infer what those icons depict or that candidate ownership is proven.

#### Next local helper prepared

- Prepared `/mnt/data/zohar-x1-uml-nested-jpeg-check.py`; it is local only, not committed to GitHub.
- It reads only the already generated `zohar-x1-uml-page-layout-audit-v2.json`. It does not reopen the ISO, need the extractor or header-trace helper, create another report by default, inspect pixel bytes, or emit text/image data.
- For each raw SOI in the pointer-to-candidate gap, it interprets the recorded marker trace's `length_field_offset` and segment length to determine whether the candidate start lies inside the declared payload of APP0/APP13/APP2 or another segment. It groups candidates by exact SHA-256 and lists the pages in each group, plus the raw marker-trace patterns.
- Preparation checks passed: Python bytecode compilation, CLI help, and a synthetic self-test that proves a candidate nested in a declared APP13 payload is detected using JPEG segment-length arithmetic. This validates the checker mechanics, not the user's ISO data.

#### Next action

1. Save `zohar-x1-uml-nested-jpeg-check.py` in Downloads.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-nested-jpeg-check.py"
   ```
3. Confirm whether all 115 candidates fall within APP13 payload boundaries, inspect the four candidate hash groups/pages, and compare the raw SOI offset with each candidate's relative position inside APP13. If the pattern is consistent, the next step will be a format-level decision about whether the runtime should extract a nested preview or whether these table entries refer to another object.
4. Do not patch UML offsets or the runtime decoder yet. Page 0079's lone direct-SOI invalid header also remains unclassified.
5. Preserve the independent `AUDIT_RESULT: ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL` pass and the nine confirmed RST0-terminated icon classifications. No further conversion or full extraction is needed.

No ISO, game data, packs, images, extracted assets or local JSON files were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — All 115 distant pointers confirmed to contain a nested JPEG inside APP13; classify remaining 32 exceptions

#### User-run nested-candidate check

- The user ran `zohar-x1-uml-nested-jpeg-check.py` against the existing page-layout v2 JSON. It found **115/115** distant records with a candidate 48x48 JPEG starting inside a declared APP13 (`FFED`) payload; **0 rows** lacked a containing segment.
- In every row the nested JPEG begins exactly **406 bytes after the APP13 payload start**. The nearest raw wrapper SOI appears 1–36 bytes after the table pointer; the actual embedded JPEG start is about 431–485 bytes after the table pointer.
- APP13 segment lengths are 1164, 1186, 1198 or 1212 bytes. At the nested JPEG start there are about 756–804 bytes left in the APP13 payload; the embedded JPEGs are 736, 757, 769 or 784 bytes, leaving a consistent 20–21-byte tail.
- The exact candidate groups are: 106 pages share one 784-byte 48x48 SHA-256 group; 7 share one 757-byte group; 1 has a 769-byte group; 1 has a 736-byte group. Raw wrapper trace shapes repeat exactly as FFE0:16 / FFED:(1164/1186/1198/1212) / FFE2:3160.
- This establishes a very strong repeated nested-JPEG structure in APP13 for the 115 distant records. It does **not yet prove semantic ownership** by the UML table slot; the table points near the wrapper start, while the candidate is an inner 48x48 JPEG in APP13. A runtime fallback should not be implemented until the other 31 and the direct page-0079 exception are classified and the actual game resource convention is documented.
- No binary bytes, ISO, images or extracted assets were opened by this check; it used the existing metadata JSON only.

#### New consolidated JSON-only classification helper

- Prepared `/mnt/data/zohar-x1-uml-reference-classification.py`; local only, not committed to GitHub.
- It reads only the already existing `zohar-x1-uml-pointer-map-v2.json`, `zohar-x1-uml-header-trace.json`, and `zohar-x1-uml-page-layout-audit-v2.json`. It does not open the ISO, re-extract pages, invoke zconv/zmod, write any report unless explicitly asked, or access image/pixel payloads.
- It classifies the **31 nearby references** by valid candidate dimensions/deltas and checks whether any of their nearby invalid SOIs are APP13 wrappers containing a separate structural JPEG. It also tests whether page `0079.uml`'s exact-SOI invalid wrapper has a structurally valid candidate inside its APP13 payload.
- It cross-checks the 115 known nested rows for APP marker name and payload offset, avoiding any fixed table-offset correction.
- Preparation checks passed: Python bytecode compilation, CLI help and synthetic APP13-boundary self-test. This tests the JSON-only analyzer mechanics; it is not yet the user's ISO result.

#### Next action

1. Save `zohar-x1-uml-reference-classification.py` in Downloads with the three existing JSON reports. No header-trace helper or extractor modules are needed for this step.
2. Run in PowerShell:
   ```powershell
   python "$env:USERPROFILE\\Downloads\\zohar-x1-uml-reference-classification.py"
   ```
3. Determine whether the 31 near references are simple offset shifts to valid JPEG headers or also have APP13 wrappers with nested images; determine whether page 0079 has a valid 48x48 or other nested candidate inside its APP13.
4. If the 31 and page 0079 also show repeated structures, the complete 347-reference map can be reclassified without further ISO extraction: direct valid JPEGs, small near-offset direct JPEGs, and nested APP13 JPEGs. Only after that should a safe runtime resolver be designed and regression-tested on the fork.
5. Do not modify runtime source or audit criteria yet; preserve the independently passed selected visual-source identity result and the nine proven RST0-terminated icon streams.

No ISO, game resources, packs, images, extracted assets or local JSON reports were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched.


### 24/12/2026 — All 347 UML table references structurally accounted for; runtime resolver implementation underway

#### Consolidated result from user's JSON-only classification

- The user ran `zohar-x1-uml-reference-classification.py`; its self-test passed and it read only the three existing metadata JSON reports.
- All **347/347** picture-table references now have a structurally validated target or a runtime-compatible direct stream:
  - **200** direct SOI table offsets with a valid JPEG header through SOS. This group includes the nine verified RST0-terminated icons.
  - **31** references with a valid nearby JPEG header within ±13 bytes (reported signed deltas range from -13 to +11). Candidate dimensions: 23×48x48, one each of 320x205, 210x251, 352x262, 170x98, 174x242, and three 22x26. All these nearby candidates terminate with EOI. None of the 31 nearby invalid SOIs is an APP13 wrapper or contains a nested valid candidate.
  - **115** distant slot-0, origin-(0,0) references whose structurally valid 48x48 JPEG lies inside an APP13 segment at payload offset exactly 406; all 115 have a matching wrapper/candidate.
  - **1** direct-SOI wrapper exception: `data/umn/0079.uml`, slot 0, offset 0xE60. It has the same APP0/APP13/APP2 wrapper and a nested 48x48 JPEG at delta +430 from the table pointer, payload offset +406 in APP13.
- Thus **116** references use a nested APP13 48x48 JPEG, and **31** use a nearby standalone JPEG. No evidence supports a global offset addition/subtraction. The format requires three explicit resolution branches: exact direct JPEG, nearby standalone JPEG, nested APP13 thumbnail.
- The 115 nested wrapper marker traces use APP0 length 16, APP13 lengths 1164/1186/1198/1212, and APP2 length 3160. The 48x48 nested JPEGs are one of four SHA-256 groups (106 copies at 784 bytes, 7 at 757 bytes, 1 at 769 bytes, 1 at 736 bytes). The APP13 nested start is always 406 bytes after its payload start and leaves 20–21 trailing bytes within the segment.
- The nine missing-EOI direct streams are individually confirmed runtime-compatible (48x48, 4:4:4, 36 MCUs, DRI=6, expected/present five RST0-RST4 markers, first post-scan marker RST0), which the runtime decoder explicitly accepts as its stop marker.
- This classification is a strong metadata/layout result, not yet proof of in-game rendering. The current `tya_uml.c` uses a strict `jpeg_size()` that requires SOI at the exact table pointer and then passes that same pointer to the decoder; that implementation cannot use the 31 nearby or 116 nested cases as currently written.

#### Runtime resolver plan

- Implement a bounded, allocation-free resolver over the in-memory UML page:
  1. Accept a direct table pointer when a JPEG header parses from exact SOI through SOS (including the nine accepted RST0-ended streams).
  2. Otherwise search only a small bounded window (±16 bytes) for exactly one nearby standalone JPEG with a valid header and EOI. Reject ambiguity rather than guessing.
  3. Otherwise find a wrapper SOI in a bounded window around the table pointer, parse its declared segments, and accept exactly one 48x48 JPEG fully contained in its APP13 payload. Reject missing/multiple candidates and out-of-bounds lengths.
- Pass the resolved inner/near/direct pointer to both foreground picture load and background-cache preload, with the page's actual file size as the bound. Do not copy or mutate source bytes.
- Add cross-platform C unit tests for direct JPEG, near offsets in both directions, nested APP13, malformed lengths, missing candidates and ambiguous candidates. Add the test to CI's selected CTest set.
- Update the metadata-only Python UML image audit to use the same three resolution branches and recognize the nine DRI/MCU-verified RST0 terminations, preserving issue visibility for malformed or ambiguous records.
- Build/CTest via GitHub Actions before any user install or manual runtime test. Do not create/install a patch pack until CI passes and a focused test package is ready.

No ISO, game data, resources, packs, images or local JSON files were uploaded. The active installed `%APPDATA%\\zohar\\data\\x1` remains untouched. The selected visual-resource byte-identity pass remains independently valid.


### 24/12/2026 — UML source resolver and audit changes committed; CI #116 in Windows Configure

#### Runtime resolver implementation

- Added games/x1/src/ov02/tya_uml_picture_resolver.h, a dependency-free, bounded, allocation-free resolver shared by game code and a portable C regression test.
- Resolution order is deliberately fail-closed:
  1. exact direct SOI, with a valid header through SOS and either EOI or a verified MCU-aligned RST0 termination;
  2. exactly one nearby standalone JPEG with EOI within ±16 bytes;
  3. exactly one 48x48 JPEG with EOI fully contained in an APP13 segment, with wrapper SOI searched only within -16/+64 bytes of the table offset.
- Every marker segment length is checked against the supplied page extent. Multiple valid nearby/nested candidates, malformed segment lengths, missing candidates and unsupported terminal conditions are rejected rather than guessed.
- RST0 direct termination is validated using SOF sampling, DRI interval, expected MCU grid/restart count and ordered RST0-based sequence; this mirrors the nine already verified 48x48 retail icons.
- games/x1/src/ov02/tya_uml.c now uses the resolver in both foreground picture_load() and background picture_decode_pixels() / cache preload. Both paths pass the page's real byte size and set request.source to the resolved direct/near/nested JPEG pointer. Source bytes are not copied or modified.
- Replaced the old unbounded local jpeg_size() SOI-at-byte-zero gate. Resolution failures are logged with page path and table offset; dimensions remain subject to the existing 512x512 runtime limit.

#### Regression tests and CI integration

- Added tests/test_x1_uml_picture_resolver.c and registered test_x1_uml_picture_resolver in tests/CMakeLists.txt and the selected Windows CTest regex in .github/workflows/ci.yml.
- C tests cover exact direct JPEG, nearby JPEG with positive and negative deltas, APP13 nested 48x48 JPEG, DRI=6/48x48 RST0–RST4 termination, malformed APP13 lengths, missing candidates, and ambiguous nested thumbnails. The fixture is synthetic and contains no game content.
- Updated tools/translation/x1_uml_image_audit.py to use equivalent direct/near/APP13 resolution and to recognize only MCU/DRI-verified RST0-ended streams. The report now records table offset, resolved offset, resolution path and terminal marker while preserving hashes and keeping page text/pixels out of output.
- Expanded tools/translation/test_x1_uml_image_audit.py with nearby JPEG, nested APP13 thumbnail and verified RST0 cases. The existing direct/standalone/private-text safeguards remain.
- GitHub Actions run #116 (51646940087) is validating commit 68e2bc0915e2b16f1d2c602de278d0460807d2db. All Python audit/regression steps passed, including the embedded UML audit. Windows dependency restoration passed; CMake Configure is in progress at the time of this update. Build, selected CTest, archive generation and upload are not yet confirmed.
- A prior run #114 was cancelled by subsequent pushes; do not count it as a validation.

#### Next gate

1. Let CI #116 complete Windows Configure, full Build, selected CTest including test_x1_uml_picture_resolver, and archive generation/upload. Verify its final conclusion and test count before preparing any user package.
2. If CI fails, inspect job logs and fix only the concrete compile/test regression, then rerun CI. Do not claim runtime readiness from the Python steps alone.
3. Once CI passes, create a local, isolated test package and plan one consolidated manual U.M.N. validation: representative direct JPEGs, near-offset JPEGs (including negative and positive deltas), APP13 icons across the four hash groups, the nine RST0 icons, and page 0079's additional images. Do not install into or overwrite the active user data.
4. No ISO conversion, 20,778-file extraction, patch pack generation or installation was performed as part of this implementation step. Preserve the independent selected visual-source byte-identity result.

No ISO, game assets, extracted resources, images, packs or local diagnostics were uploaded. The active installed %APPDATA%\zohar\data\x1 remains untouched.


### 24/12/2026 — CI #116 compiled the runtime resolver; C regression harness fixed for Release/NDEBUG

#### CI #116 diagnosis

- Windows CMake Configure passed.
- The build compiled games/x1/src/ov02/tya_uml.c successfully at Ninja step 905/2466. This confirms the new resolver header and both runtime integration call sites compile under the project's Windows Clang toolchain.
- The full build then stopped when compiling tests/test_x1_uml_picture_resolver.c: Release defines NDEBUG, which removes standard assert() expressions. The variables used only inside asserts then became unused and failed the project's -Werror policy. The error was confined to the new test harness, not the game source.
- The run #116 selected CTest and archive steps were skipped as a consequence; do not count CI #116 as green.

#### Test harness correction

- Replaced standard assert() in the new C regression harness with a local CHECK() macro that remains active regardless of NDEBUG, prints file/line/expression on failure, and exits nonzero.
- Fixed the failure-line newline formatting.
- The correction is in commit 5527868c8cf24f5c7059f4ce59219cb343262cc8. A fresh Windows CI run #118 (51648524792) has been triggered and is pending at the time of this handoff update.
- No game runtime source was changed for this particular CI fix.

#### Next gate

1. Inspect CI #118. Confirm test_x1_uml_picture_resolver.c compiles with Release/NDEBUG, the full build completes, the selected CTest run executes the new test successfully, and the archive is produced/uploaded.
2. If a later failure appears, read its exact Windows job log and correct the concrete issue; do not skip or weaken the new test.
3. Only after CI #118 passes, create an isolated Windows test package and plan one manual U.M.N. validation spanning direct images, near-offset images (both signs), APP13 icons across four hashes, nine verified restart-terminated icons, and page 0079.
4. Important audit limitation to keep explicit: the nine RST0 streams have verified dimensions, DRI interval, exact count, and ordered RST0–RST4 marker sequence, which matches the runtime's termination rule. The metadata checker does not decode JPEG entropy to independently prove each marker's exact bitstream/MCU byte position; avoid claiming that stronger proof until runtime rendering is observed.

No ISO, game data, assets, packs, images or local diagnostic reports were uploaded. The active installed %APPDATA%\zohar\data\x1 remains untouched.


### 24/12/2026 — Runtime support narrowed to SOF0; unsupported progressive JPEG regression added

#### Compatibility review

- Source review of games/x1/src/main/xgl_jpeg.c confirmed the outer decoder dispatches only JPEG_MARKER_SOF0 (0xC0) to StartOfFrame(). It does not implement SOF1/SOF2 or other SOF variants.
- The initial resolver's broad SOF marker set could therefore accept a progressive/alternate JPEG header, allocate based on its dimensions, then pass it to a decoder that does not initialize the frame from that marker. This was too permissive even though the sampled retail UML candidates use baseline SOF0.
- Narrowed x1_uml_is_sof_marker() in the C resolver to SOF0 only.
- Narrowed only the UML runtime-resolution path in the Python audit to SOF0 too. The standalone JPEG inventory retains its broader generic SOF parsing so unrelated standalone images are not reclassified by the game decoder's limitation.
- Added explicit C and Python regression cases which mutate a synthetic baseline JPEG's SOF0 to progressive SOF2 and require the runtime resolver/audit to reject it.

#### Commits and CI status

- C resolver SOF0 restriction: 9eed1c9074b7f0a4ada00fb37f8f43f0d42a472b
- Python audit runtime-only SOF0 enforcement: 37ce7ca89527f4ce290c33adaae49c1a7bc8fbd8
- C unsupported-SOF regression: 4654279e73c4d17b136cb94ce36cd731b677a02e
- Python unsupported-SOF regression: 6b4fffe21ba12b53ba89b483b103c73caa75f3d8
- These commits supersede the earlier pending CI #118 run from before this refinement. A new CI push run should be used for validation.
- CI #116 had already successfully compiled the modified runtime games/x1/src/ov02/tya_uml.c before it failed on the C test harness's NDEBUG/assert issue; that is evidence the runtime call-site integration compiled, not a green build.

#### Next gate

1. Verify a new CI run after the SOF0 and Release-safe CHECK() changes. Require all Python tests, CMake Configure, full build, selected CTest (including test_x1_uml_picture_resolver), archive creation and artifact upload to succeed.
2. Only then create an isolated Windows test package and plan a single consolidated manual U.M.N. validation. No installer or patch pack should be installed to the active user data before that.
3. Do not broaden decoder support to progressive JPEGs. The runtime code explicitly implements baseline SOF0 only.

No ISO, game assets, packs, images, raw extraction, or local diagnostic JSON was uploaded. The active installed %APPDATA%\zohar\data\x1 remains untouched.


### 24/12/2026 — CI #122 status after SOF0 hardening

- The SOF0-only runtime resolver, SOF0-only UML audit mode, Release-safe C CHECK() harness, and progressive-SOF rejection regressions are included in CI push run #122 (51648950970) for source commit 6b4fffe21ba12b53ba89b483b103c73caa75f3d8.
- All Python audit/manifest steps have completed successfully, including the updated UML audit and the test that rejects a synthetic SOF2 image from the X1 runtime resolution path.
- Windows CMake Configure completed successfully. The full Windows build is currently in progress; CTest, archive generation and artifact upload are pending. No final CI conclusion is available yet.
- The older run #116 is definitively failed only at compiling the test harness because of NDEBUG-disabled assert(); run #118 was superseded/cancelled by the SOF0 refinement. Neither is a successful delivery.
- No runtime package should be shared or installed until #122 finishes Build, selected CTest (especially test_x1_uml_picture_resolver), archive generation, and artifact upload successfully.


### 24/12/2026 — CI #122 fully passed; isolated portable Windows test archive verified

#### CI #122 final result

- GitHub Actions run #122 (51648950970) completed with conclusion SUCCESS for source commit 6b4fffe21ba12b53ba89b483b103c73caa75f3d8 on work/ptbr-compat.
- All Python checks passed, including the updated UML audit's direct/near/APP13 paths, RST0 handling, and SOF2 rejection.
- Windows CMake Configure passed.
- Full Windows build completed successfully (Ninja reached 2466/2466). The modified tya_uml.c, bounded picture resolver, and C regression target all compiled.
- Selected CTest completed **13/13 passed, 0 failed** in 12.24 seconds. The log explicitly confirms test_x1_uml_picture_resolver passed. This test covers direct, positive/negative nearby, APP13 nested, DRI=6 RST0–RST4, malformed lengths, missing targets, ambiguous nested thumbnails and unsupported SOF2 rejection.
- Release archive generation and artifact upload both passed. No public GitHub Release was published; this was a build-only CI artifact.

#### Verified CI artifact and local isolated package

- CI artifact: zohar-windows-x86_64, artifact ID 17794900266, 33,074,260 bytes, expires 2027-03-24, outer artifact SHA-256 02208337ecc8dabe2c67aeb928f9cd75469c15a026563251cdd590f11b162bdc.
- The outer GitHub artifact ZIP contains one inner distribution ZIP. The inner archive was extracted and checked: zohar-0.4.2-windows-x86_64.zip, SHA-256 ef230c6d12b859b58dceedb45140c114489fbeb65ee068d8286b283f496da221.
- Prepared a separate user test archive at /mnt/data/zohar-0.4.2-windows-x86_64-ci122-isolated-test.zip. It contains the original distribution with an empty portable.txt beside zohar.exe, forcing the program to keep settings and game data in its extracted folder instead of %APPDATA%\zohar. This is a local handoff copy, not a GitHub Release.
- Isolated ZIP: 33,146,546 bytes; SHA-256 12f1cebbcd48bdf7939152f8f0e37b7ec5396910fd52aae6c842791795ee86ae. ZIP CRC test passed; 92 entries; one expected root folder; no nested ZIPs; portable.txt is zero bytes; no main.zpk/render.zpk/game data is included.
- Executable SHA-256: zohar.exe d2a4b92bd7911a63eee738d16515c49279b5f79f66ba541ee532b4f13fc5a054; PE MZ signature verified. The accompanying zconv/zmod executables are also present and their hashes were recorded in the local verification.
- The package is a clean application distribution only. It can be launched in an isolated portable folder, but actual U.M.N. image rendering still requires Episode I game packs in that portable folder. Do not point it at the active %APPDATA%\zohar\data\x1 and do not copy/mutate the active data as part of this handoff.

#### Next action

1. Provide the isolated ZIP to the user for a separate launcher/profile test. Instruct them to extract it to a new folder and run zohar.exe from there; the included portable marker keeps the test profile separate.
2. For actual U.M.N. rendering verification, prepare a distinct test data\x1 profile on a drive with enough free space. Do not reuse or modify active AppData game packs. The test profile will need converted main.zpk and render.zpk; no game data is bundled in this archive.
3. Once an isolated profile has game data, perform one consolidated manual pass over representative direct images, both positive/negative nearby offsets, each of the four APP13 icon hashes, all nine RST0-terminated icons, and page 0079's slots 0–5. Capture only runtime/log summaries, not user game assets.
4. No ISO, extracted assets, images, text dumps, converted game packs or user data were uploaded. The active %APPDATA%\zohar\data\x1 remains untouched.


### 24/12/2026 — CI #124 aprovada; resolvedor UML endurecido contra ambiguidades; revisão do upstream 0.4.2

#### Reforço do resolvedor UML

- Após a implementação inicial e CI #122, uma revisão de segurança lógica encontrou dois casos-limite:
  1. O resolvedor C tratava múltiplos JPEGs próximos como "nenhum candidato" e podia então tentar o fallback APP13. Agora o resultado é tri-state: único, ausente ou ambíguo. Ambiguidade próxima é rejeitada imediatamente e nunca cai para outro formato.
  2. O helper APP13 examinava apenas o primeiro segmento APP13. Agora percorre todos os segmentos APP13 consecutivos do wrapper e conta os candidatos válidos em todos eles; múltiplas miniaturas ou múltiplos wrappers são rejeitados.
- O espelho Python usa a mesma regra e também relata explicitamente ambiguidades próximas e APP13.
- Novos testes sintéticos C e Python cobrem: duas imagens JPEG próximas mesmo quando há um wrapper APP13 válido; dois segmentos APP13 no mesmo wrapper contendo cada um uma miniatura candidata; rejeição por ambiguidade.
- Alterações restritas a:
  - games/x1/src/ov02/tya_uml_picture_resolver.h
  - tests/test_x1_uml_picture_resolver.c
  - tools/translation/x1_uml_image_audit.py
  - tools/translation/test_x1_uml_image_audit.py
- Nenhuma imagem real, conteúdo ISO, texto de página, pack do jogo ou recurso extraído foi incluído nos testes ou enviado ao GitHub.

#### CI #123 e correção dos fixtures

- A primeira execução após a alteração lógica, CI #123 (run ID 51668234203), falhou apenas na etapa Python do auditor UML: os dois novos fixtures e a busca por marcadores JPEG usavam barras duplicadas, produzindo bytes de texto escapado em vez dos marcadores binários FF D8.
- Corrigida a representação dos bytes em tools/translation/x1_uml_image_audit.py e tools/translation/test_x1_uml_image_audit.py. A lógica C não precisou de alteração por causa dessa falha de fixture.
- A execução subsequente CI #124 (run ID 51668502637), no commit 29936a367d219131bc20848f6af0a90818d942c2, terminou com conclusão SUCCESS:
  - Suíte Python: 44 testes de mapeamento, 20 do adaptador de importação, 3 de auditoria de cena/dados e 10 do auditor UML passaram; o teste de identidade de recursos X1 também passou.
  - Os dois scripts de diagnóstico/auditoria PowerShell 5.1 passaram pelas verificações de sintaxe e self-tests.
  - Configure CMake do Windows passou.
  - Build Windows completo passou.
  - CTest selecionado: 13/13 passaram, 0 falharam. test_x1_uml_picture_resolver passou explicitamente. test_text_forms e test_zr_image_replace_default ficaram como Skipped por suas condições/recursos de teste; não contam como falhas.
  - A geração de zohar-0.4.2-windows-x86_64.zip e o upload do artefato também passaram. Nenhuma GitHub Release pública foi criada.
- Artefato CI #124: zohar-windows-x86_64, ID 17801134059, 33.073.731 bytes, SHA-256 02eb979144809f618205899141af6978a9455ed9845653f058ea6fc1e087307b, expira em 24/03/2027.
- CI #124 valida compilação, testes automatizados e criação do pacote; não valida a renderização das imagens UML dentro do jogo.

#### Revisão de upstream 0.4.2

- O upstream OpokXeno/project-zohar publicou 0.4.2 (commit b9614546a4ea3404fe13d57d6652da23225e16a6; release publicada em 22/12/2026), sete commits à frente da base 0.4.1 registrada anteriormente no handoff.
- Comparei os arquivos relevantes com os commits upstream. As alterações verificadas diretamente relevantes ao Episode I já estavam presentes no fork com blobs idênticos:
  - correção da ordem das sombras da fonte HD no Episode I (#132): games/x1/src/main/xgl_font.c;
  - otimização do pipeline de conversão de vídeo HD e correção da matriz de cores FCC (#136): base/services/video/zv_convert.cpp, base/services/video/zv_convert.h, docs/base/video.md e tests/test_zv_filter.cpp;
  - bump de versão para 0.4.2: CMakeLists.txt.
- A mudança do overlay F1 para navegação por controle/HiDPI (#131) continua divergente no fork; foi deixada de fora desta etapa por não ser necessária ao trabalho atual de tradução/UML do Episode I. Nenhuma sincronização ampla, merge ou rebase do upstream foi feita.
- O usuário confirmou que o launcher do pacote portátil isolado da CI #122 abre normalmente no Windows. Isso valida a inicialização do aplicativo, não a entrada no U.M.N. nem a renderização das imagens.

#### Próximo gate de runtime

1. Fazer o teste U.M.N. apenas em perfil portátil separado com main.zpk e render.zpk convertidos para esse perfil. A instalação ativa em %APPDATA%\\zohar\\data\\x1 permanece protegida: não copiar, substituir ou criar symlink para os packs ativos.
2. Quando existir esse perfil isolado, executar uma única rodada consolidada com exemplos diretos, offsets próximos positivos/negativos, os quatro grupos de hash das miniaturas APP13, os nove ícones terminados em RST0 e os slots 0–5 da página 0079.
3. Não gerar nem instalar patch pack antes da validação manual de runtime. CI verde não substitui essa verificação.
4. A análise upstream e CI não exigiram nova leitura/conversão da ISO. Nenhum dado de jogo, conteúdo extraído, imagem ou relatório local foi enviado. A pasta ativa %APPDATA%\\zohar\\data\\x1 permaneceu intocada.


### 24/12/2026 — CI #125 aprovada; paridade fail-closed entre auditor UML Python e runtime C

#### Correção complementar de paridade

- Uma revisão após CI #124 encontrou uma diferença de comportamento: quando o offset exato do registro começa com um cabeçalho JPEG SOF0/SOS estruturalmente válido, mas o fluxo não termina em EOI nem no caso RST0 aceito pelo runtime, o C já rejeitava o registro imediatamente. O auditor Python, porém, poderia tentar resolver uma miniatura APP13 como fallback.
- O auditor Python agora reconhece primeiro um cabeçalho SOF0 direto. Se esse cabeçalho ocupa o offset solicitado, mas não tem um terminal EOI/RST0 suportado, ele gera erro e não procura candidatos próximos/APP13.
- Foram adicionados testes sintéticos equivalentes em C e Python: um SOF0/SOS direto incompleto seguido, dentro da janela de busca, por um wrapper APP13 que contém uma miniatura válida. Os dois lados precisam rejeitar o offset; o APP13 não pode mascarar o fluxo direto inválido.
- Arquivos alterados no commit `608d52b1d36bba7208c48e4c1affc2844db37ca2`:
  - `tools/translation/x1_uml_image_audit.py`
  - `tools/translation/test_x1_uml_image_audit.py`
  - `tests/test_x1_uml_picture_resolver.c`
- O código C de runtime não precisou mudar nesta rodada; a alteração C foi o teste de regressão que fixa o contrato já implementado.

#### CI #125

- Workflow run: `51670824068`, commit `608d52b1d36bba7208c48e4c1affc2844db37ca2`, branch `work/ptbr-compat`.
- Resultado final: **SUCCESS**. Configure, Build, testes sintéticos, geração do arquivo Windows e upload do artefato concluíram com sucesso; job de Release pública ficou skipped.
- Suítes Python:
  - 44 testes de mapeamento OV1/bridge;
  - 20 testes do adaptador de importação font-aware;
  - 3 testes de auditoria agregada;
  - auditoria de identidade de recursos X1 passou;
  - 11 testes de auditoria UML passaram, incluindo a regressão de cabeçalho direto inválido sem fallback APP13.
- Os dois scripts de diagnóstico/auditoria PowerShell 5.1 passaram por seus checks.
- CMake Configure e `cmake --build --preset release` passaram no Windows. O log não contém erro de build; o alvo do novo teste `test_x1_uml_picture_resolver.exe` foi compilado e linkado.
- CTest selecionado: 13 testes, 0 falhas. `test_x1_uml_picture_resolver` passou explicitamente; `test_text_forms` e `test_zr_image_replace_default` foram Skipped por condições próprias do ambiente/teste, sem contar como falhas.
- O pacote `zohar-windows-x86_64` foi carregado com sucesso no GitHub Actions:
  - Artifact ID: `17803250982`
  - Tamanho: `33,073,742` bytes
  - SHA-256 do ZIP de artifact: `2c30f7617dabaa7e17d73e7dacd81d47f99e5d24dc037fb2a0c8d4b2eabf2626`
  - Expira em `24/03/2027`.
- O artifact é de CI; nenhuma GitHub Release pública foi criada.

#### Situação após CI #125 e próximo gate

1. O resolvedor UML agora é fail-closed nas prioridades: cabeçalho direto SOF0 reconhecido; JPEG standalone único próximo; miniatura 48x48 única dentro de APP13. Ambiguidades não são aceitas nem mascaradas por fallback.
2. O auditor Python e o resolvedor C compartilham os mesmos casos de regressão para cabeçalho direto inválido, candidatos próximos ambíguos e múltiplas miniaturas/segmentos APP13.
3. A CI confirma compilação e comportamento sintético. Ainda não confirma renderização visual dos 347 registros no jogo.
4. O próximo teste em jogo continua condicionado a um perfil portátil isolado com packs convertidos. A instalação ativa `%APPDATA%\\zohar\\data\\x1` permanece protegida; não copiar, substituir ou criar symlink para `main.zpk`/`render.zpk` ativos.
5. Não gerar/instalar o patch pack final antes da validação manual do perfil isolado e da rodada consolidada de páginas UML. Nenhum arquivo da ISO, pack, imagem ou recurso extraído foi enviado ao GitHub.



### 24/12/2026 — Revisão do decoder UML: contrato de JPEG do runtime e correção dos fixtures

#### Auditoria técnica antes da mudança

- A revisão foi feita nos arquivos:
  - `games/x1/src/ov02/tya_uml_picture_resolver.h`
  - `games/x1/src/ov02/tya_uml.c`
  - `games/x1/src/main/xgl_jpeg.c`
  - `tests/test_x1_uml_picture_resolver.c`
  - `tools/translation/x1_uml_image_audit.py`
  - `tools/translation/test_x1_uml_image_audit.py`
- O consumidor real `StartOfFrame()` lê a quantidade de componentes do SOF0 e o primeiro fator de amostragem. O consumidor `StartOfScan()` avança exatamente 12 bytes no cabeçalho SOS e decodifica incondicionalmente os componentes Y, Cb e Cr.
- Portanto, para o caminho de imagens U.M.N. usado pelo runtime do Episode I, aceitar apenas o marcador SOF0 não era suficiente: o resolvedor também precisava exigir o SOF0 de três componentes (comprimento 17) e o SOS de três componentes (comprimento 12). Sem esses limites, o resolvedor poderia classificar como utilizável um fluxo que o decoder legado interpretaria com deslocamento incorreto.
- A restrição foi aplicada somente ao resolvedor U.M.N. em runtime e ao modo runtime do auditor. A leitura genérica de JPEG standalone no inventário não foi restringida.

#### Commits desta etapa

- `78612a70b5d1ad05f8714929bdad853769f5b4e4` — `fix: validate Episode I UML JPEG component and scan layout`
  - O resolvedor C passou a exigir SOF0 de três componentes e SOS de três componentes com comprimento exato.
  - O espelho Python recebeu as mesmas verificações.
  - Os fixtures C/Python passaram de JPEG sintético de um componente para JPEG baseline de três componentes.
  - Foram adicionados testes para rejeitar Nf=1, Ns=1 e SOS com comprimento não canônico.
- A primeira execução de CI associada a esse commit foi a **#126**, run `51679273222`, e terminou em **failure**. A falha ocorreu em `test_ambiguous_nearby_candidates_do_not_fall_through_to_app13`: depois de aumentar corretamente os fixtures para três componentes, os dois blobs do teste passaram a se sobrepor; o primeiro JPEG deixou de ser um candidato válido. A falha apontou uma premissa incorreta do fixture, não uma falha de compilação ou do resolvedor.
- `e6cd7ed696e7bdc4e989fc4303c45134b9f4f6f0` — `test: model overlapping UML ambiguity fixtures correctly`
  - O cenário de ambiguidade foi reconstruído para que o JPEG externo e a miniatura interna sejam dois JPEGs completos e válidos, com início dentro da janela de ±16 bytes.
  - Um wrapper APP13 separado também foi posicionado dentro da janela maior de descoberta, para garantir que um fallback não esconda a ambiguidade.
  - A suíte Python da CI #127 passou: 12 testes da auditoria UML, além das suítes anteriores de mapeamento, adaptador de importação, auditoria de cenas/recursos e verificações PowerShell.

#### Estado real da CI #127 no checkpoint deste registro

- Workflow run: `51679467548`, execução **#127**, commit `e6cd7ed696e7bdc4e989fc4303c45134b9f4f6f0`, branch `work/ptbr-compat`.
- Confirmados como sucesso: auditorias/testes Python, verificações PowerShell e etapa CMake `Configure`.
- A etapa `Build` estava **in_progress** no último exame. O CTest selecionado, o upload do artifact e o resultado final da execução ainda não estavam disponíveis.
- Não contar a CI #127 como aprovada até que o workflow reporte `completed/success` e o CTest confirme explicitamente `test_x1_uml_picture_resolver`.
- A CI #126 permanece registrada como falha do fixture. Não apagar nem reclassificar esse resultado histórico.

#### Estado do fork / upstream neste checkpoint

- O repositório original `OpokXeno/project-zohar` não recebeu alterações.
- A revisão de release/tag/commits confirmou que o fork já contém as atualizações relevantes da versão upstream **0.4.2**, tag `0.4.2`, commit `b9614546a4ea3404fe13d57d6652da23225e16a6`. Não foi encontrado commit upstream posterior pendente para portar.
- A base da branch continua `edad942ec37448c0740d9e282a8aaea24f88583e`; a comparação com `main` permanece sem commits atrás. Nenhum merge, rebase, force-push ou alteração de base foi feito.

#### Observação de revisão pendente

- Uma nova leitura do fluxo de fallback identificou um caso ainda a endurecer: quando o offset exato começa por SOI e depois revela um marcador SOF incompatível ou uma estrutura SOF/SOS malformada, o parser C retorna o mesmo valor usado para “não há frame direto”. Isso pode permitir tentar nearby/APP13 depois de um frame direto inválido.
- A próxima alteração deverá distinguir explicitamente três estados: JPEG baseline válido, wrapper SOI sem frame (incluindo o wrapper APP13 legítimo cujo próprio SOI coincide com o offset de tabela, como o caso da página 0079) e frame JPEG inválido/não suportado. O terceiro estado deve falhar fechado; o segundo deve continuar elegível para a descoberta APP13. O espelho Python e testes C/Python precisam reproduzir esse contrato.
- A mudança acima ainda não foi implementada neste checkpoint. Não alterar a resolução da página 0079 sem manter um teste específico que prove que o wrapper APP13 cujo SOI está exatamente no offset solicitado continua funcionando.

#### Próximo gate permanece visual e local

- A CI sintética não substitui o teste de renderização dentro do jogo. Ainda falta validar manualmente as páginas U.M.N. no perfil portátil isolado, incluindo imagens diretas, offsets próximos positivos/negativos, os grupos de hashes APP13, os nove ícones terminados em RST0 e os slots 0–5 da página 0079.
- Nenhum patch pack final deve ser gerado/instalado antes desse teste. Não copiar, substituir ou criar symlink para `main.zpk`/`render.zpk` da instalação ativa em `%APPDATA%\\zohar\\data\\x1`.
- Nenhuma ISO, imagem, pack ou conteúdo extraído foi enviado ao GitHub. Nenhuma release pública foi criada; a integração RecompLauncher permanece exclusivamente local.



### 25/12/2026 — CI #127 concluída; parser UML distingue wrapper sem frame de frame inválido

#### Correção do registro anterior: CI #127

- O checkpoint imediatamente anterior foi escrito enquanto a execução ainda estava ativa; a execução terminou depois com **SUCCESS**.
- Workflow run #127: `51679467548`, commit testado `e6cd7ed696e7bdc4e989fc4303c45134b9f4f6f0`.
- CMake Configure e build Windows concluíram com sucesso.
- CTest selecionado: **13 testes, 0 falhas**. `test_x1_uml_picture_resolver` passou explicitamente; `test_text_forms` e `test_zr_image_replace_default` foram Skipped pelas condições do próprio teste/ambiente, não falharam.
- Build do arquivo Windows `zohar-0.4.2-windows-x86_64.zip` concluído. Artifact:
  - ID `17806922654`
  - Nome `zohar-windows-x86_64`
  - Tamanho `33,074,301` bytes
  - SHA-256 `251e795011845f0c17629b7ad03bdaca0c1383d3e1609a972a0edebc3b1d729d`
  - Expiração `24/03/2027`
- A CI #127 não publicou release; o artifact é somente resultado de build automatizado.

#### Nova implementação: parser de estado tri-state

- Commit `9486f4577a3d4e95cfddfc61c4595f008a46b08a` — `fix: distinguish UML JPEG wrappers from invalid direct frames`.
- Em `games/x1/src/ov02/tya_uml_picture_resolver.h`, `x1_uml_jpeg_header()` agora retorna `X1UmlJpegHeaderStatus` com três estados:
  - `X1_UML_JPEG_HEADER_VALID`: frame baseline SOF0/SOS compatível com o decoder real;
  - `X1_UML_JPEG_HEADER_NO_FRAME`: SOI seguido por segmentos de wrapper, sem um frame JPEG direto;
  - `X1_UML_JPEG_HEADER_INVALID`: frame SOF incompatível ou estrutura JPEG malformada.
- O parser reconhece toda a família de marcadores SOF. Apenas SOF0 no layout de três componentes aceito pelo decoder pode resultar em frame válido; SOF progressivo e outros SOFs são inválidos.
- Segmentos truncados/malformados, SOF duplicado, dimensões inválidas, SOS sem SOF, SOS com número de componentes incorreto ou comprimento diferente de 12 são inválidos. O resolvedor encerra imediatamente nesses casos e não tenta ocultá-los com nearby/APP13.
- O estado NO_FRAME continua permitindo o fluxo histórico de resolução de wrappers, inclusive APP13 cujo SOI está exatamente no offset indicado pela tabela.

#### Testes C/Python e segunda parte da implementação

- Commit `5be39c4a14165d7bc9c75e15f200a58ba7e5f6fb` — `fix: fail closed on invalid direct UML JPEG frames`.
- `tools/translation/x1_uml_image_audit.py` possui o mesmo probe tri-state do C. `_parse_jpeg_header(runtime_only=True)` só devolve header para o estado VALID; a resolução direta falha explicitamente para INVALID e continua para nearby/APP13 apenas para NO_FRAME.
- Testes C e Python cobrem quatro tipos de frame direto inválido com um fallback APP13 válido próximo:
  1. SOF2 progressivo não suportado;
  2. SOF0 com contagem de componentes inválida;
  3. SOS com contagem de componentes inválida;
  4. SOS com comprimento não canônico.
  Cada um precisa ser rejeitado sem cair para APP13.
- Também foi adicionado um teste C e um Python em que o offset da tabela coincide exatamente com o SOI do wrapper APP13; ambos precisam resolver a miniatura 48x48 com resolução APP13. Esse fixture fixa a fronteira relevante da página 0079 sem incluir qualquer recurso real do jogo.
- O parser genérico de JPEG usado pelo inventário de imagens standalone continua separado do contrato restrito do decoder U.M.N. do Episode I.

#### CI #129 no checkpoint deste registro

- Workflow run: `51735124386`, execução **#129**, commit `5be39c4a14165d7bc9c75e15f200a58ba7e5f6fb`, branch `work/ptbr-compat`.
- A suíte `Test X1 embedded UML image audit` terminou em **success**, incluindo os testes novos.
- No último exame, o job Windows seguia em `Configure`; build e CTest ainda não haviam começado. **Não contar CI #129 como aprovada** até existir resultado final `completed/success` e confirmação explícita do teste C `test_x1_uml_picture_resolver`.
- A CI #128 foi cancelada pelo próprio workflow `cancel-in-progress: true` quando o commit complementar de testes foi enviado; não é resultado de falha do código e não substitui a #129.

#### Estado da branch e próximo passo

- Última comparação verificada contra `main`: **342 commits à frente, 0 atrás**; merge-base continua `edad942ec37448c0740d9e282a8aaea24f88583e`.
- A branch e o repositório original permanecem separados; não houve merge, rebase, force-push, alteração de base ou modificação em `OpokXeno/project-zohar`.
- A próxima ação é concluir a CI #129, corrigindo qualquer falha antes de seguir. Só depois disso retomar o gate visual: perfil portátil separado, packs convertidos para esse perfil e rodada consolidada de imagens U.M.N. incluindo direct, nearby, APP13, RST0 e os slots 0–5 da página 0079.
- Não gerar/instalar patch pack final antes da validação visual. A instalação ativa `%APPDATA%\\zohar\\data\\x1` permanece intocada; não copiar/substituir/criar symlink para `main.zpk`/`render.zpk` ativos.
- Nenhuma ISO, imagem, pack, texto de jogo ou recurso extraído foi enviado ao GitHub. RecompLauncher segue somente para uso local; nenhuma release pública foi criada.


### 25/12/2026 — CI #129 concluída com sucesso; último gate sintético fechado

- Workflow run **#129**, ID `51735124386`, commit de código testado `5be39c4a14165d7bc9c75e15f200a58ba7e5f6fb`, branch `work/ptbr-compat`: **completed / SUCCESS**.
- Passaram as auditorias Python de mapeamento overlay/tabela, adaptador de importação com fontes, auditoria agregada de cenas/dados, identidade de recursos de texto/visuais e auditoria de imagens U.M.N.
- Os dois scripts PowerShell 5.1 passaram pelas verificações de sintaxe e autotestes isolados.
- CMake Configure e Build Windows passaram. O executável de teste C `test_x1_uml_picture_resolver.exe` foi compilado e o teste foi executado com sucesso.
- CTest selecionado: **13 testes, 0 falhas**. `test_x1_uml_picture_resolver` passou explicitamente; `test_text_forms` e `test_zr_image_replace_default` foram Skipped pelas condições próprias do ambiente/teste.
- Artifact Windows:
  - Nome: `zohar-windows-x86_64`
  - ID: `17828832939`
  - Tamanho: `33,074,524` bytes
  - SHA-256: `df3f77c5eafb89f07bfe3ba62e5983d709716cbabc7e85adce69f0d1e016930a`
  - Expiração: `25/03/2027`
- A execução não publicou release; o artifact é apenas o arquivo produzido pela CI.

#### O que esse sucesso prova — e o que ainda não prova

- Fecha a validação automatizada da implementação tri-state do resolvedor UML: C e Python concordam sobre JPEG válido, wrapper sem frame e frame inválido; o fallback APP13 legítimo no offset exato continua coberto.
- Confirma que a branch compila novamente em Windows e que os testes sintéticos selecionados passam.
- **Não prova** que a ISO modificada inteira converte sem ressalvas, que todos os textos traduzidos foram aplicados, nem que imagens/fontes/páginas U.M.N. aparecem corretamente em uma sessão real. A validação visual local continua pendente.
- Próximo gate técnico: preparar/usar somente o perfil portátil isolado com os packs convertidos e executar a rodada visual consolidada (imagens diretas, nearby, APP13, RST0 e slots 0–5 da página 0079). Não tocar na instalação ativa em `%APPDATA%\\zohar\\data\\x1` e não gerar/instalar patch pack final antes desse teste.
- Estado do fork permanece: branch `work/ptbr-compat`, HEAD de código testado acima; a documentação deste checkpoint é um commit posterior, somente docs e com `[skip ci]`. Nenhuma alteração no upstream, ISO ou dados de jogo.


### 25/12/2026 — OV10 estático ampliado: 295 endereços com validação de proveniência (CI #143 em andamento)

#### Estado real do fork e upstream

- Repositório de trabalho: mYagoSec/project-zohar-ptbr, branch work/ptbr-compat.
- HEAD de código desta etapa: 36e882e63a422c46c2a306acccffabaf250d6318 (test: separate OV10 rodata and combined address fixtures).
- Comparação atual antes deste checkpoint documental: main...work/ptbr-compat = 358 commits à frente, 0 atrás; merge-base edad942ec37448c0740d9e282a8aaea24f88583e. Nenhum merge, rebase, force-push, alteração de base ou escrita em main foi feito.
- O upstream OpokXeno/project-zohar permanece na release/tag 0.4.2, commit b9614546a4ea3404fe13d57d6652da23225e16a6. Os arquivos relevantes ao Episode I verificados nesta revisão têm blobs idênticos no fork: games/x1/src/main/xgl_font.c, tests/test_x1_font_hd_shadow.c, base/services/video/zv_convert.cpp, base/services/video/zv_convert.h, tests/test_zv_filter.cpp e docs/base/video.md. Não há atualização relevante pendente para portar nesta etapa; a alteração upstream de overlay F1/HiDPI permanece fora do escopo. O repositório original não foi alterado.

#### Integração do manifesto OV10 v2

- A revisão dos commits depois do checkpoint #129 encontrou o manifesto tools/translation/x1_ov10_elf_text_addresses.json no schema zohar-x1-elf-text-address-map-v2: 11 endereços comprovados em .rodata e 284 arrays estáticos inicializados adicionais em .data.
- O inventário combinado cobre 295 endereços/chaves distintas de 416 chaves da tabela ov10.en.txt. Das 289 células estáticas registradas, 284 têm evidência completa; cinco permanecem explicitamente excluídas. Buffers graváveis, .bss e outros casos sem prova não são promovidos.
- Commits desta implementação:
  - ea46286e3aebfa2ae3a7cb47cf03cc0c117b018f — feat: map verified OV10 static data text arrays: helper de validação v2, mapa combinado, tags .rodata/.data, testes e documentação.
  - 9f07dcb55e51d74c6e2600b2e60a42e1c1a026c0 — fix: validate OV10 source and port array names separately: separa o símbolo original do decomp (symbol) do nome atual da variável no port (cell_variable), preservando a validação de ambos.
  - 36e882e63a422c46c2a306acccffabaf250d6318 — test: separate OV10 rodata and combined address fixtures: mantém o teste sintético .rodata isolado dos 284 novos registros .data e ajusta o teste negativo para a mensagem de rejeição real.
- load_ov10_address_map() agora confere schema e proveniência pinned, cobertura integral dos mapas/evidências, existência das chaves, unicidade de endereços e chaves, seção e limites ELF, extensão integral dos arrays sem sobreposição, arquivos permitidos, commit de origem, declaration_shape do símbolo original, declaração char efetiva no código atual do fork e a linha exata X1_TEXT_ARRAY_CELL(variable, X1_TEXT_OV10_KEY). Qualquer divergência de registro é rejeitada.
- O build_report() marca cada entrada comprovada com address_section (.rodata ou .data); a CLI da família ov10 usa o validador combinado. A documentação docs/x1/translation-diagnostics.md descreve a cobertura 295/416 e a fronteira dos cinco casos não comprovados.
- Verificação independente do conteúdo atual do fork: 284/284 linhas de registro, 284/284 declarações port char, 284/284 formas declarativas do símbolo original, 284/284 extensões dentro da seção .data; zero intervalos sobrepostos, zero variáveis duplicadas e 295 chaves existentes/únicas. Essa verificação do manifesto/código não substitui a comparação com o dump real do jogo.

#### Histórico de CI e estado da CI #143

- #140 (51750548621, HEAD anterior beb254779970c0b4b1fd9557829d4e751974a150) falhou porque o teste ainda esperava o schema v1 enquanto o manifesto já era v2.
- #141 (51755288354, ea46286...) falhou na inicialização do teste: a validação confundia o nome do símbolo original com a variável x1_ do port. A validação foi corrigida sem relaxar a regra.
- #142 (51755418173, 9f07dcb...) executou 47 testes do bridge e encontrou duas falhas em expectativas dos testes: a fixture .rodata esperava indevidamente o mapa combinado, e a expressão regular da mensagem do teste negativo não correspondia ao texto real. O comportamento de rejeição do registro alterado ocorreu como esperado.
- CI #143, run 51755515429, testa o commit 36e882e... na branch correta. No momento deste checkpoint:
  - Testes de overlay/bridge, adaptador font-aware, auditoria agregada de cena/dados, manifesto de identidade texto/visual e auditoria UML passaram.
  - Verificações PowerShell 5.1 dos scripts de diagnóstico e auditoria visual passaram.
  - Instalação de ferramentas Windows e restore da biblioteca de vídeo passaram.
  - CMake Configure passou.
  - Build Windows x86_64 está em andamento.
  - CTest (Test synthetic disc converters), geração do arquivo e upload do artefato ainda não começaram/não foram confirmados.
  - Portanto, #143 ainda não é sucesso. Não preparar pacote local com base nela até o resultado final.
- O workflow ignora alterações exclusivas de PROJECT_HANDOFF.md e docs/**; este checkpoint documental não deve cancelar a execução de código #143. A etapa de publicação pública continua separada e não foi acionada.

#### O que ainda não foi validado localmente

- O manifesto novo ainda não foi aplicado ao dump local real txfam_ovl.py dump. O dump documentado anteriormente contém 8.660 linhas e 564 registros OV10, mas seu estado atual no PC do usuário precisa ser conferido antes de reutilizar. Não presumir que as 284 novas entradas aparecerão todas no dump.
- Ainda não foi gerado um novo relatório local OV10 nem executado o adaptador real com txcodec.py e um CSV-base recém-extraído/confirmado. Não houve novo zmod diff, zmod check, geração de ZPK, instalação de patch ou teste de jogo.
- A auditoria --MediaOnly de filmes/legendas, que agora pode reutilizar um par existente main.zpk/render.zpk em modo somente leitura, não foi executada. Os recursos de jogo e os relatórios continuam locais; nenhum dado, ISO, imagem, texto ou pack foi enviado/commitado.
- O gate visual U.M.N. do handoff permanece obrigatório: perfil portátil separado, sem tocar em %APPDATA%\zohar\data\x1, e rodada consolidada cobrindo imagens diretas, offsets nearby positivos/negativos, APP13, os nove fluxos RST0 e slots 0–5 da página 0079. Nenhum patch pack final antes dessa validação.

#### Próximas ações

1. Concluir e verificar a conclusão real da CI #143 (Build, CTest e artefato); registrar o resultado exato, inclusive skipped e hash/ID do artefato, se criado.
2. Depois de #143 verde, sincronizar apenas os arquivos de código/manifesto necessários para uma árvore local limpa, executar os testes e gerar o novo relatório OV10 usando o dump local existente somente se ele ainda estiver disponível. Imprimir/enviar apenas contagens e status; nunca enviar rows.json, relatório JSON, source_text ou strings extraídas.
3. Revisar as contagens mapped, .rodata, .data, unmapped, ambiguous, conflicts, hide e lock. Só então executar o adaptador com txcodec.py real, preservando todas as flags hide/lock. Não forçar importação de registros ocultos/travados e não criar/instalar patch ZPK nesta etapa.
4. Continuar a validação local de filmes/legendas e o gate U.M.N. portátil em uma rodada controlada. Packs ativos e ISO permanecem intocados.

Nenhuma ISO, imagem, texto de jogo, pack, recurso extraído ou relatório com strings foi enviado ao GitHub nesta etapa. RecompLauncher permanece local; nenhuma release pública foi criada.


### 25/12/2026 — CI #143 aprovada; parser de resultado do MediaOnly corrigido (CI #144 em andamento)

#### Correção do checkpoint anterior: CI #143

- Workflow run #143, ID 51755515429, executado no commit de código 36e882e63a422c46c2a306acccffabaf250d6318, branch work/ptbr-compat: **completed / SUCCESS**.
- Passaram todos os testes Python: bridge overlay/tabela (47 testes), adaptador font-aware, auditoria agregada de cenas/dados, identidade de recursos e auditoria UML.
- Passaram as duas verificações Windows PowerShell 5.1: diagnóstico PT-BR e runner isolado de auditoria visual.
- Instalação de ferramentas Windows, restore da biblioteca de vídeo, CMake Configure e Build passaram.
- CTest selecionado: **13 testes, 0 falhas**; 11 passaram e dois foram skipped:
  - Passaram: 'test_x1_uml_picture_resolver', 'test_zmod_tool', 'test_zv_filter', 'package_archive', 'legal_scan_archive', 'test_x1_gsmem', 'test_x1_render_pack', 'test_x1_texture_twin', 'test_x1_convert', 'test_game_convert', 'test_x1_fixed_text_tables'.
  - Skipped: 'test_text_forms' e 'test_zr_image_replace_default' (condições dos próprios testes/ambiente).
- ZIP Windows produzido e Actions artifact enviado:
  - Nome: zohar-windows-x86_64
  - ID: 17835899633
  - Tamanho: 33,074,275 bytes
  - SHA-256 do artifact ZIP: aee7b314c0964acbef9cd12540f8dad6ebcfca6db8ec687b61d3ca7255a02ea9
  - Expiração: 25/03/2027.
- Nenhuma GitHub Release pública foi criada. Este sucesso valida o código e os testes sintéticos; não confirma a aplicação do novo mapa ao dump local nem o comportamento em jogo.

#### Nova revisão: parser do resultado da auditoria de filmes/legendas

- Durante a preparação do próximo gate local, foi identificado um defeito real em tools/translation/x1_visual_preservation_audit.ps1: no ramo -MediaOnly, o split era escrito com barras duplicadas (\\r?\\n) numa string PowerShell literal. Isso não separava a saída real do Python em linhas CRLF/LF; o AUDIT_RESULT: poderia não ser reconhecido mesmo quando a comparação era válida.
- Commit 09c64249c4c562e187071fc52500b5297c103b18 — fix: parse media audit result markers on PowerShell 5.1.
- Adicionada Get-AuditResultLabel, que seleciona a última linha AUDIT_RESULT: e retorna AUDIT_RESULT: NOT_REPORTED quando nenhum marcador existe. O helper agora é usado tanto por -MediaOnly quanto pelos ramos de mídia e identidade visual da auditoria completa.
- Autotestes adicionados para CRLF, LF, seleção do último marcador e falha fechada quando o marcador está ausente. O script emite AUDIT_RESULT_PARSER_SELF_TEST: PASS; o workflow exige esse marcador e verifica que o helper está presente.
- Esta alteração não toca em conversão, decodificação, ISO, pack ou recursos do jogo.

#### CI #144 — estado verificado deste checkpoint

- Workflow run #144, ID 51763199290, testa o commit 09c64249c4c562e187071fc52500b5297c103b18 em work/ptbr-compat.
- Todos os testes Python passaram, incluindo bridge OV10, adaptador, auditorias de cena/dados, identidade e UML.
- As verificações PowerShell 5.1 passaram, incluindo a nova execução do autoteste AUDIT_RESULT_PARSER_SELF_TEST.
- Instalação de ferramentas Windows e restore da biblioteca de vídeo passaram.
- No momento do checkpoint, CMake Configure está em andamento; Build, CTest e artifact ainda não têm resultado confirmado. **Não contar #144 como sucesso** até a conclusão final completed / success.

#### Estado da branch

- HEAD atual: 09c64249c4c562e187071fc52500b5297c103b18.
- Comparação verificada contra main: **360 commits à frente, 0 atrás**; merge-base edad942ec37448c0740d9e282a8aaea24f88583e.
- Permanecem intactas as regras de branch: nenhum merge, rebase, force-push, alteração de base, escrita no upstream ou publicação de Release.

#### Próxima ação

1. Concluir e confirmar a CI #144, incluindo Build, CTest e artifact.
2. Se #144 passar, preparar uma única execução local -MediaOnly -ExistingMainPack, reutilizando %APPDATA%\\zohar\\data\\x1\\main.zpk e o render.zpk adjacente somente para leitura. A conversão não será repetida; a extração raw de filmes/legendas e os logs ficam em uma pasta temporária nova. O runner ainda exige zconv.exe como parâmetro de validação, embora não o invoque no modo de reuso.
3. Usar a ISO já registrada nesta documentação e C:\Users\Yago\Xenosaga1PythonExtractor; nunca pedir novamente esses caminhos enquanto continuarem válidos. Respeitar o limite de espaço livre de 16 GB do runner; não reduzi-lo preventivamente.
4. Depois da auditoria de mídia, voltar ao dump OV10 local: atualizar/verificar a árvore local do fork, executar bridge apenas sobre o dump existente se ele ainda estiver válido, revisar contagens e flags hide/lock; não enviar rows.json, relatórios com source_text, ISO ou recursos.
5. Manter o gate U.M.N. portátil e o bloqueio contra geração/instalação de patch pack final até existir validação visual em jogo. A instalação ativa %APPDATA%\\zohar\\data\\x1 não pode ser substituída ou modificada.

Nenhuma ISO, imagem, texto de jogo, pack, extração ou relatório contendo strings foi enviado ou commitado. RecompLauncher continua exclusivamente local; nenhuma release pública foi criada.


### 25/12/2026 — CI #144 aprovada; pacote Windows x64 verificado; auditoria MediaOnly pronta para execução local

#### Resultado final da CI #144

- Workflow run #144, ID 51763199290: **completed / success**, branch `work/ptbr-compat`, commit de código testado `09c64249c4c562e187071fc52500b5297c103b18`.
- Todas as etapas relevantes passaram: testes Python (bridge OV10, adaptador font-aware, auditorias agregadas, identidade de recursos e UML), verificações PowerShell 5.1 do script de diagnóstico e da auditoria visual isolada (incluindo `AUDIT_RESULT_PARSER_SELF_TEST`), instalação de ferramentas Windows, restore da biblioteca de vídeo, CMake Configure e Build.
- CTest: **13 testes, 0 falhas**; 11 passaram e 2 foram skipped (`test_text_forms`, `test_zr_image_replace_default`). Passaram `test_x1_uml_picture_resolver`, `test_zmod_tool`, `test_zv_filter`, `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert`, `test_game_convert` e `test_x1_fixed_text_tables`.
- Geração do arquivo de distribuição e upload do Actions artifact passaram. Nenhuma GitHub Release pública foi criada.

#### Artefato #144 baixado e inspecionado

- Artifact: `zohar-windows-x86_64`, ID `17840391747`, 33,074,327 bytes, SHA-256 do ZIP do artifact `2fe808845668a2f40262f10c80e4c66ce7d66a9ad924e196d8c93ce109f793c5`; expira em 25/03/2027.
- ZIP interno `zohar-0.4.2-windows-x86_64.zip`: 33,148,786 bytes, SHA-256 `c42028200fa3298a009950969101147b998cbcbe0316b1f87016a80bd59c0836`. ZIP interno íntegro (testzip sem erros), 91 entradas, uma única pasta raiz `zohar-0.4.2-windows-x86_64/`, sem ZIP aninhado.
- `zconv.exe`, `zmod.exe` e `zohar.exe` são executáveis PE AMD64 (`0x8664`). O pacote não contém `main.zpk`, `render.zpk` nem ISO. Os packs de projeto `x1.project.zpk`, `x2.project.zpk` e `x3.project.zpk` são arquivos de projeto distribuídos pela build, não substitutos dos packs ativos do usuário.
- Classificação e finalidade: pacote de ferramentas/build do Zohar 0.4.2 para esta auditoria local. **Não é patch PT-BR novo, não compila a ISO e não é ainda um pacote de jogo/tradução para teste de gameplay.**

#### Procedimento local aprovado para a próxima etapa — somente auditoria MediaOnly

- Script validado na CI: `tools/translation/x1_visual_preservation_audit.ps1`, blob `f26da6ce2cc91bdcc8b4691eb0ee955ac20177ac`, branch `work/ptbr-compat`. Interface confirmada: `-IsoPath`, `-ZconvExe`, `-ZmodExe`, `-ExtractorRoot`, `-MediaOnly`, `-ExistingMainPack`; limite padrão `MinimumFreeSpaceGB = 16`.
- Depois de atualizar o checkout local para o commit `09c64249c4c562e187071fc52500b5297c103b18`, extrair o ZIP interno em `C:\Users\Yago\Desktop\Zohar-MediaAudit\` (a pasta resultante deve ser `C:\Users\Yago\Desktop\Zohar-MediaAudit\zohar-0.4.2-windows-x86_64\`) e executar em Windows PowerShell 5.1:
```powershell
$ZoharRoot = 'C:\Users\Yago\Desktop\Zohar-MediaAudit\zohar-0.4.2-windows-x86_64'
& 'C:\Users\Yago\project-zohar-ptbr\tools\translation\x1_visual_preservation_audit.ps1' `
  -IsoPath 'C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso' `
  -ZconvExe (Join-Path $ZoharRoot 'zconv.exe') `
  -ZmodExe (Join-Path $ZoharRoot 'zmod.exe') `
  -ExtractorRoot 'C:\Users\Yago\Xenosaga1PythonExtractor' `
  -ExistingMainPack (Join-Path $env:APPDATA 'zohar\data\x1\main.zpk') `
  -MediaOnly
```
- O modo `-MediaOnly -ExistingMainPack` reutiliza o `main.zpk` existente e o `render.zpk` adjacente somente para leitura; não substitui os packs ativos nem repete a conversão. `zconv.exe` é exigido como parâmetro/caminho válido, mas não é invocado pelo fluxo de reuso MediaOnly. Extração temporária e logs ficam no diretório de trabalho novo; o limite padrão de 16 GB livres não deve ser reduzido sem análise.
- O usuário deve compartilhar apenas o resumo/linhas de status finais da execução. Não solicitar nem receber ISO, packs, imagens, strings extraídas, `rows.json`, JSON de relatório ou outros dados locais do jogo.

#### Próximos passos e limites

1. Executar a auditoria MediaOnly acima e revisar o marcador final `AUDIT_RESULT`, contagens e eventuais avisos/erros.
2. Depois da auditoria de mídia, voltar ao dump OV10 local: conferir se o dump existente continua válido, gerar/revalidar os dados localmente, revisar mapped, .rodata, .data, unmapped, ambiguous, conflicts, hide e lock. Só depois executar o adaptador real com `txcodec.py`; não forçar textos hide/lock e não gerar/instalar patch ZPK neste passo.
3. O gate visual U.M.N. em perfil portátil separado continua obrigatório antes de qualquer patch final. Não tocar em `%APPDATA%\\zohar\\data\\x1` além da leitura dos packs prevista na auditoria.
4. **Teste jogando é uma etapa posterior e recomendada**, assim que existir patch PT-BR realmente novo, integrado e validado. O pacote CI #144, isoladamente, não deve ser apresentado como versão nova de tradução/gameplay.

Nenhuma ISO, arquivo protegido, recurso de jogo, pack ativo, extração ou relatório com strings foi enviado ao GitHub. Nenhuma release pública foi criada.


### 25/12/2026 — Auditoria local de filmes: 103 PSS idênticos; corrigido caminho dos IPU (CI #146)

#### Resultado da execução local do usuário

- A primeira execução real de `-MediaOnly -ExistingMainPack` foi concluída sem erros de extração/leitura e sem alterar os packs instalados.
- `zmod` extraiu 103 recursos de mídia; o comparador selecionou 103 entradas da ISO e 103 arquivos raw do pack.
- Resultado byte a byte: **103 idênticos, 0 diferentes, 0 ausentes do pack, 0 raw-only, 0 erros de leitura/decodificação, 0 caminhos ISO duplicados, 0 raw duplicados e 0 recursos exatos esperados ausentes**.
- Distribuição do comparador: chain 1 = 45, chain 2 = 58, chain 0 = 0. A documentação do extrator identifica 45 filmes PSS na chain1 e 58 cutscenes na camada oculta do DVD (layer1), coerente com os 103 arquivos comparados.
- O runner retornou `AUDIT_RESULT: REVIEW_REQUIRED` porque o manifesto antigo tratava `data/movie/full/*.ipu` como caminho obrigatório e não encontrou entradas nesse local. O padrão opcional `data/movie/mpeg2/*.cap` também estava ausente, mas isso não constitui erro. A mensagem `Optional visual patterns absent from ISO` era um rótulo genérico incorreto no auditor (agora substituído por `Optional path patterns absent from ISO`).
- Referência técnica do extrator para o disco USA: a árvore `chain0/movie/` guarda clipes pequenos em `movie/small/*.ipu`; os logos `namco.ipu` e `logo_msi.ipu` ficam entre os arquivos soltos na raiz de `data/`. O runtime também usa caminhos virtuais `movie/full`, portanto o padrão exclusivo `data/movie/full/*.ipu` não representava a organização dos arquivos físicos da ISO.
- O usuário compartilhou apenas o resumo de contagens/status; nenhuma ISO, pack, recurso bruto ou relatório local foi recebido. O pack existente foi reutilizado em modo somente leitura. A limpeza da pasta temporária raw foi retida pelo runner no caminho de falha/review para diagnóstico; nenhum conteúdo foi alterado no pack ativo.

#### Correção aplicada

- Commit `10f57beece260e7ea85791f1c9e2515c0fcca4d0` — `fix: audit Episode I IPU streams at their retail paths`.
  - `MEDIA_RESOURCE_PATTERNS` agora usa `**.ipu`, cobrindo clipes físicos em `movie/small/`, logos na raiz e quaisquer outros picture streams do disco, sem depender do caminho virtual `movie/full`.
  - PSS `data/movie/mpeg2/*.pss` continua obrigatório.
  - CAP `data/movie/mpeg2/*.cap` permanece opcional.
  - O rótulo de contagem de opcionais foi generalizado para não dizer incorretamente "visual" durante uma auditoria de mídia.
- Commit `00f625e63d6fe99e5e0a7548fa826ca70e50bb0e` — `test: cover retail Episode I IPU paths in media audit`.
  - Testes agora cobrem IPU em `data/movie/small/`, logos `data/namco.ipu`, caminho virtual `data/movie/full/`, exigência de pelo menos um IPU e opcionalidade de CAP.
- CI #146, run `51819605047`, testa o commit `00f625e...` em `work/ptbr-compat`. Estado no momento deste checkpoint: `in_progress`; não declarar a correção aprovada até Build, CTest e artifact finalizarem como `completed / success`.

#### Próxima ação

1. Concluir a CI #146 e verificar os testes do novo manifesto de mídia.
2. Se aprovada, pedir ao usuário uma execução única de auditoria usando o novo `x1_resource_identity_audit.py` (baixado do commit testado pela CI), mantendo o mesmo ISO, extractor e packs somente para leitura. A nova extração deve encontrar os IPU reais além dos 103 PSS já comparados.
3. Compartilhar apenas as novas contagens/resultados agregados. Não pedir ISO, arquivos raw, strings ou relatórios JSON.
4. Somente após a auditoria de mídia limpa, avançar ao dump OV10 e aos gates visuais já definidos. Ainda não gerar/instalar patch ZPK nem pedir teste de gameplay.


### 25/12/2026 — CI #146 aprovada; manifesto de mídia corrigido para IPU reais do disco USA

#### Resultado final da CI #146

- Workflow run #146, ID `51819605047`: **completed / success**, branch `work/ptbr-compat`, commit de código testado `00f625e63d6fe99e5e0a7548fa826ca70e50bb0e`.
- Todos os testes Python passaram, incluindo `X1 resource identity audit tests passed` com novos casos para `data/movie/small/*.ipu`, logos `data/namco.ipu`, compatibilidade com o caminho virtual `data/movie/full/*.ipu`, exigência de ao menos um IPU e opcionalidade de CAP.
- As verificações PowerShell 5.1 passaram; instalação das ferramentas Windows, restore da biblioteca de vídeo, CMake Configure e Build Windows x86_64 passaram.
- CTest selecionado: **13 testes, 0 falhas**; 11 passaram e 2 foram skipped (`test_text_forms`, `test_zr_image_replace_default`). Passaram `test_x1_uml_picture_resolver`, `test_zmod_tool`, `test_zv_filter`, `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert`, `test_game_convert` e `test_x1_fixed_text_tables`.
- ZIP de distribuição gerado e Actions artifact publicado. Nenhuma GitHub Release foi criada.

#### Artefato CI #146

- Nome `zohar-windows-x86_64`, artifact ID `17862675395`, tamanho do artifact externo 33,074,559 bytes, SHA-256 `8be0ff679b3c1e7eb56f4d149774cb2fd01b6cd5fbd4aa3dd7931e042b3c38e4`; expira em 25/03/2027.
- ZIP interno `zohar-0.4.2-windows-x86_64.zip`: 33,148,784 bytes, SHA-256 `ec796eb3482b60f9b6a6164379b8f8ec651605519b8f2a5a120bbbfd9a769aca`; 91 entradas, teste ZIP sem erros, raiz única `zohar-0.4.2-windows-x86_64/`.
- Contém os executáveis `zconv.exe`, `zmod.exe`, `zohar.exe`; não contém ISO, `main.zpk` ou `render.zpk`. A alteração #146 é no auditor Python e nos testes, não em uma nova tradução PT-BR nem no runtime de jogo.

#### Atualização da primeira auditoria real e correção de caminho

- Na execução local anterior, o usuário confirmou 103 entradas ISO e 103 arquivos raw de mídia, todos **byte-identical (103)**, com zero diferenças, zero ausentes, zero arquivos raw-only, zero erros de leitura/decodificação e zero duplicatas. Chain 1 = 45 e chain 2 = 58.
- O status `REVIEW_REQUIRED` era exclusivamente causado pela exigência incorreta `data/movie/full/*.ipu`, que não mapeava a disposição física do disco USA. A ausência de CAP permaneceu opcional. Os 103 PSS comparados não apresentaram problema.
- Manifesto corrigido em `10f57beece260e7ea85791f1c9e2515c0fcca4d0`: `**.ipu` seleciona IPUs em toda a árvore, incluindo `movie/small/` e logos na raiz; PSS continua obrigatório e CAP opcional.
- Testes corrigidos/adicionados em `00f625e63d6fe99e5e0a7548fa826ca70e50bb0e`; aprovação integral na CI #146 confirmada.

#### Próxima execução local autorizada

- Não é necessário baixar novamente o pacote binário CI #146; o executável instalado em `C:\Users\Yago\Desktop\zohar-0.4.2-windows-x86_64\` permanece adequado.
- Baixar **os dois scripts** (`x1_visual_preservation_audit.ps1` e `x1_resource_identity_audit.py`) do commit imutável `00f625e63d6fe99e5e0a7548fa826ca70e50bb0e` para a mesma pasta temporária. Os hashes atuais na branch são PS1 `f26da6ce2cc91bdcc8b4691eb0ee955ac20177ac` e Python `652ba5e55374c2ba185abca5025258f1a54eb209`.
- Reexecutar o runner com os mesmos caminhos de ISO e extractor, `-ExistingMainPack`, `-MediaOnly` e um `WorkRoot` novo. O runner vai chamar somente `zmod extract` sobre o pack instalado para obter os PSS e todos os IPU físicos, e então fazer comparação local byte a byte; não invoca zconv no modo de reuso e não substitui packs. Reextração é necessária porque a pasta raw da execução anterior não continha os IPUs, pois o padrão antigo não os selecionava.
- O runner atual remove `media-raw` somente quando a comparação termina limpa; em caso de revisão/falha, mantém os arquivos raw e logs em `%TEMP%` para inspeção local. Compartilhar somente resumo agregado/status, sem arquivos raw ou conteúdo da ISO.
- Observação de apresentação: a linha antiga `Pacotes temporários` imprime o diretório dos packs ativos ao usar `-ExistingMainPack`; apesar do rótulo ruim, o código abre `main.zpk/render.zpk` somente para leitura e usa outra pasta `WorkRoot` para a extração temporária. Essa mensagem deve ser melhorada em uma futura revisão do runner.

Nenhuma ISO, pack, recurso, extração, texto de jogo ou relatório local foi enviado/commitado. Nenhuma alteração foi feita na instalação ativa durante a execução observada. Nenhuma release pública foi criada.


### 25/12/2026 — Runner MediaOnly: rótulo dos packs reutilizados corrigido (CI #148 aprovada)

- A execução real do usuário confirmou que `-ExistingMainPack` reusa `main.zpk` e `render.zpk` do diretório ativo somente para leitura e grava a extração/logs em `WorkRoot` separado. Porém, a linha `Pacotes temporários` imprimia `$convertedRoot`, que nesse modo aponta para a pasta ativa dos packs; isso era um rótulo ambíguo, não uma gravação.
- Commit `8e0d64875d9f120b2b5b12f3fa738f65a4093053` — `fix: label reused Episode I packs as read-only`: a saída MediaOnly agora imprime explicitamente `Packs existentes (somente leitura):` quando reusa packs, e `Packs convertidos nesta execução:` somente no caminho de conversão isolada.
- Commit `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d` — `test: require clear read-only pack label in PowerShell audit`: a checagem estática Windows PowerShell 5.1 da CI exige o marcador de saída correto.
- CI #147 (run 51821488089) foi cancelada pela regra de concorrência após novo push, antes das verificações relevantes. CI #148 (run 51821498700) testa o commit `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d` e concluiu `completed / success` em 25/12/2026. O job `windows-x86_64` terminou com sucesso; o job `release` ficou `skipped`, sem publicação de GitHub Release.
- Ao baixar a cópia local do PS1 para o Windows PowerShell 5.1, salvar/reescrever como UTF-8 com BOM antes de executar para evitar caracteres acentuados corrompidos na saída do console. Isso só afeta a exibição dos textos, não o processamento/bytes.
- Após CI #148 verde, a próxima execução local deve baixar PS1 e Python do commit imutável `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`, validar que o Python contém `"**.ipu"` e que o PS1 contém `Packs existentes (somente leitura):`, reexecutar `-MediaOnly -ExistingMainPack` com novo WorkRoot, sem converter novamente. O novo manifesto deve extrair os PSS e todos os IPU físicos e deixar CAP opcional.


#### Verificação complementar do curinga de extração `**.ipu`

- Revisado `tools/zmod/zmod_tool.cpp` no commit `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`, função `glob()` / `chosen()` (comentários e implementação próximos às linhas 199–235).
- O próprio `zmod` documenta `**` como curinga que atravessa componentes/pastas, enquanto `*` fica restrito a um componente. A função `glob()` trata `**` com busca através dos caracteres de caminho; `chosen()` aplica o padrão a caminhos e ancestrais de diretório.
- Portanto, `**.ipu` é suportado pelo extrator C++ e cobre tanto `data/movie/small/*.ipu` quanto `data/namco.ipu` / `data/logo_msi.ipu`. A confirmação é de código-fonte; a contagem exata desses arquivos ainda precisa vir da próxima execução local, sem presumir antecipadamente quantos existem no pack convertido.


#### Resultado final da CI #148 — verificação do runner MediaOnly

- Workflow run #148, ID `51821498700`, URL https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51821498700: **completed / success**, branch `work/ptbr-compat`, commit testado `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`.
- Passaram os cinco grupos de testes Python (bridge OV10, adaptador font-aware, auditorias agregadas, manifesto de identidade de texto/mídia e auditoria UML), as duas verificações PowerShell 5.1, instalação de ferramentas Windows, restore da biblioteca, CMake Configure e Build.
- O Build compilou os alvos Windows x86_64. CTest executou **13 testes, 0 falhas**; 11 passaram e 2 foram skipped (`test_text_forms`, `test_zr_image_replace_default`). O ZIP de distribuição foi gerado e enviado como Actions artifact. O job `release` ficou `skipped`; nenhuma GitHub Release pública foi criada.
- Artifact `zohar-windows-x86_64`, ID `17862778329`, 33,074,409 bytes, SHA-256 do artifact externo `8e580a1b08fb162c31789d059ecc33318e0a67320435fa75afbeb223ba99167b`, expira em 25/03/2027. Não é necessário baixar o pacote novamente para a auditoria local: os executáveis Zohar 0.4.2 já existentes do usuário permanecem compatíveis; as mudanças deste marco são no manifesto Python e no texto/checagem do runner, sem alteração de runtime C++.
- Verificados no commit testado: PS1 blob `01bcb94e05f7e19b9796974b8b0a119699f3a062`, com parâmetro `-MediaOnly`, reuso explícito somente leitura de `main.zpk` e `render.zpk`, WorkRoot novo e a saída `Packs existentes (somente leitura):`; Python blob `652ba5e55374c2ba185abca5025258f1a54eb209`, com padrão `**.ipu`, PSS obrigatório e CAP opcional.
- O curinga recursivo `**.ipu` também foi confirmado na implementação de glob de `zmod` em `tools/zmod/zmod_tool.cpp` do mesmo commit.
- Próxima ação local autorizada: executar uma única vez a auditoria `-MediaOnly -ExistingMainPack` com os scripts baixados do commit imutável `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`. Reutilizar os packs instalados em modo somente leitura; extrair e comparar PSS e IPU em um WorkRoot novo sob `%TEMP%`; CAP permanece opcional; não repetir conversão, não gerar ZPK e não tocar nos packs ativos.
- O PS1 baixado de Raw GitHub deve ser regravado em UTF-8 com BOM para a saída acentuada ficar legível no Windows PowerShell 5.1. O comando fornecido ao usuário deve validar os arquivos, caminhos e sintaxe PS1 antes de iniciar a extração.
- O usuário compartilhará somente o resumo de contagens e status do console, sem enviar logs completos, ISO, packs, imagens, vídeos, arquivos raw, JSONs ou strings.


### 25/12/2026 — auditoria local MediaOnly concluída: 236 recursos byte-identical

- O usuário executou o runner da CI #148 com os scripts originais verificados pelos Git blob SHA-1 e a cópia PS1 em UTF-8 com BOM.
- Execução: `-MediaOnly -ExistingMainPack`, reutilizando `%APPDATA%\\zohar\\data\\x1\\main.zpk` e `render.zpk` somente para leitura; sem conversão ISO, sem escrita nos packs ativos.
- WorkRoot em D: `D:\\Zohar-MediaAudit\\media-ci148-e6573387fb0e40a6acb9b26955537a97\\`; os logs permanecem em sua subpasta `logs`.
- Resultado local: `Arquivos brutos extraídos: 236`; comparador retornou exit 0 e `AUDIT_RESULT: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL`; runner emitiu `MEDIA_AUDIT_COMPLETE: ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL` e código final 0.
- A pasta de extração bruta `media-raw` foi removida automaticamente após a comparação limpa. Os packs ativos, ISO e arquivos de tradução não foram modificados.
- Isso fecha a identidade byte-a-byte dos recursos de mídia selecionados pelo manifesto atual (IPU recursivos, PSS e CAP opcional). Não equivale a aprovação visual de todas as texturas/U.M.N. nem a teste runtime; os gates visuais e de gameplay permanecem separados.
- Duas tentativas anteriores pararam antes da extração: falta de espaço na unidade C: e uma verificação de hash feita sobre a cópia PS1 já convertida para BOM. A terceira execução corrigiu ambos, baixou/verificou os originais e concluiu; não tratar os erros anteriores como falhas da ISO.

#### Próximo bloco — validar OV10 v2 contra o dump real

- O código de bridge atual no commit testado `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d` contém o manifesto OV10 v2: 11 endereços `.rodata` + 284 endereços `.data`, total 295/416 chaves; cinco células registradas continuam excluídas sem prova suficiente.
- O dump histórico local conhecido de `txfam_ovl.py dump` tem 8.660 linhas, incluindo 564 registros OV10. Caminho histórico: `%TEMP%\\x1-ovl-rows-0407b0579e474735bf32ef87d4da0f90.json`. Reutilizá-lo somente se ainda existir e passar validação estrutural; caso contrário, regenerar o dump localmente na unidade D: a partir da ISO já registrada.
- Preparar uma execução exclusivamente `--family ov10`, usando bridge, tabela `ov10.en.txt`, manifesto v2 e os três arquivos C de registro baixados do commit imutável. Report JSON e dump ficam locais. Mostrar apenas contagens agregadas: total de rows, OV10 IDs/endereço esperados presentes, .rodata/.data, mapped, unmapped/ambiguous/conflict, hide/lock e duplicatas. Nunca mostrar/compartilhar `source_text`, JSONs ou IDs individuais.
- Não executar o adaptador ainda. Primeiro comparar presença real dos endereços com o mapa, inspecionar flags e conflitos por contagem, e só então preparar a próxima etapa com `txcodec.py` e CSV-base em uma saída candidata separada. Sem `--include-hidden`, sem `--allow-warnings`, sem promoção do draft, sem `zmod diff/check` até a revisão das contagens.
- Nenhum ZPK novo será gerado/instalado e a instalação ativa permanece intocada durante esse bloco.


### 26/12/2026 — OV10 v2 validado contra o dump real: 128 endereços únicos mapeados

- O usuário executou o bridge OV10 v2 com arquivos baixados do commit imutável `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`; os seis blobs passaram na verificação SHA-1. O dump antigo foi reutilizado após validação estrutural: 8.660 linhas e 564 linhas/IDs OV10. Não foi necessária nova extração da ISO.
- Manifesto comprovado: **295 endereços/chaves** (11 `.rodata`, 284 `.data`). No dump da ISO, foram encontrados **128 endereços únicos presentes**: dois em `.rodata` e 126 em `.data`; 167 endereços do manifesto não aparecem nesse dump. A ausência não deve ser interpretada automaticamente como texto faltante ou endereço defeituoso.
- Bridge: **128 mapeamentos**, 128 linhas associadas ao mapa de endereços, zero unmapped, zero ambiguities, zero linhas de conflito e zero key conflicts.
- Flags nos 128 mapeamentos: 128 sem flags; zero hide-only, zero lock-only e zero hide+lock.
- Integridade da associação: zero chaves Zohar duplicadas e zero endereços de origem duplicados.
- Interpretação: conjunto estruturalmente limpo para avançar ao adaptador real. Isso ainda não prova que todos os 128 valores podem ser codificados pela fonte/face de fonte do port. O próximo gate é executar `x1_text_import_adapter.py` contra a base limpa original `text/card-game.csv` e o `txcodec.py` local, sem `--include-hidden` nem `--allow-warnings`, produzindo uma tabela candidata em diretório novo na unidade D:. Revisar contagens agregadas e recusas; não imprimir nem compartilhar source_text/JSON.
- Caminhos:
  - Dump reutilizado: `%TEMP%\\x1-ovl-rows-0407b0579e474735bf32ef87d4da0f90.json`.
  - Bridge report local: `D:\\Zohar-MediaAudit\\ov10-v2-8f09a205c51f422a9ed062b5fe2099e4\\reports\\ov10-map.json`.
  - CSV-base original: `%TEMP%\\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\\text\\card-game.csv`, exportado anteriormente com o zmod.exe 0.4.1 e com 416 linhas de dados (conforme inventário salvo).
  - Extractor/codec: `C:\\Users\\Yago\\Xenosaga1PythonExtractor\\txcodec.py` (requer `font.py` ao lado).
  - Adaptador fixado no mesmo commit: `tools/translation/x1_text_import_adapter.py`, blob `fb3242375a74b30b9b6e8fda6693351f44b89106`.
- A saída candidata será uma nova cópia derivada do CSV-base, nunca escrita sobre o base ou o draft anterior. Nenhuma alteração de CSV, mod, ZPK, ISO ou pack instalado foi realizada nesta etapa.
## Marco local — OV10 real: adapter/codec (26/12/2026)

Foi executado localmente o adapter `tools/translation/x1_text_import_adapter.py` do commit imutável `10aa3aefbd33d9680f0d624275a0ce1e2ab1db7d`, com integridade confirmada pelo Git blob SHA-1 esperado `fb3242375a74b30b9b6e8fda6693351f44b89106`. O pré-check validou o relatório OV10 v2 com 128 mappings únicos (2 `.rodata`, 126 `.data`), sem mappings ambíguos/conflitantes, e o CSV-base limpo com 416 linhas.

Resultado agregado do codec real:
- 128 mappings recebidos pelo adapter.
- 120 linhas codificadas com sucesso no formato de texto do Zohar.
- 8 linhas recusadas deliberadamente: 3 ocultas e 5 bloqueadas no CSV-base. Nenhuma flag foi ignorada; não foi usado `--include-hidden` nem `--allow-warnings`.
- 0 warnings do codec; 0 erros de codificação; 0 chaves ausentes no CSV-base; 0 conflitos de bytes; 0 entradas vazias; 0 outros motivos de recusa.
- Contabilização fechada: 120 codificadas + 8 recusadas = 128 mappings.
- CSV candidato com 416 linhas; 0 alterações em `id`, `context` e `original`; 120 alterações em `text`; 0 IDs duplicados no CSV-base e no candidato.
- Exit code do adapter = 1 exclusivamente pelas 8 recusas de segurança hide/lock esperadas; não indica falha do codec.

Arquivos locais privados:
- Candidato: `D:\\Zohar-MediaAudit\\ov10-adapter-a5eeb786668f488590c456e13ba7c941\\candidate\\text\\card-game.csv`
- Relatório detalhado (contém conteúdo textual privado; não compartilhar): `D:\\Zohar-MediaAudit\\ov10-adapter-a5eeb786668f488590c456e13ba7c941\\adapter-report.json`
- Logs e scripts da execução: `D:\\Zohar-MediaAudit\\ov10-adapter-a5eeb786668f488590c456e13ba7c941\\`

O candidato continua isolado. O CSV-base e o draft consolidado anterior não foram alterados; nenhum `ZPK` foi criado ou instalado. As 8 linhas hide/lock permanecem sem importação. Próximo passo: comparar o candidato com o `card-game.csv` do draft consolidado anterior, substituir somente essa tabela numa nova cópia de trabalho e rodar `zmod diff`/ `zmod check`; preservar integralmente o draft anterior e os estados hide/lock.
## Marco local — integração OV10 no draft consolidado validada por ZMOD (26/12/2026)

A integração local do candidato OV10 foi concluída sem conflitos, preservando o draft consolidado anterior.

Comparação/merge seguro:
- CSV-base, CSV antigo do draft e candidato OV10 comparados por esquema, ordenação de IDs, metadados e textos; as 416 linhas e os metadados `id`, `context` e `original` permaneceram idênticos.
- O draft anterior continha 1 alteração em `card-game.csv`.
- O candidato OV10 apresentava 120 alterações contra o CSV-base.
- 119 alterações foram novas e importadas; 1 já existia no draft com o mesmo texto; 0 conflitos.
- Resultado integrado: 120 linhas alteradas em `card-game.csv`, de 416.
- As outras cinco tabelas (`menus.csv`, `battle.csv`, `title-and-terminal.csv`, `casino.csv`, `agws-game.csv`) foram copiadas e verificadas byte a byte, sem alterações.
- A integração foi feita numa nova pasta; o draft anterior permaneceu intacto.

Validação ZMOD 0.4.1:
- `zmod diff`: exit 0; exatamente seis tabelas de texto reconhecidas, 6 arquivos alterados, 0 arquivos inteiros, 0 members, 0 pictures, 0 outras formas e 0 data tables. Contagens: agws-game 12, battle 762, card-game 120, casino 8, menus 297, title-and-terminal 17.
- `zmod check`: exit 0; 6 text files, 0 itens fora do layout, 0 erros e 0 conflitos com 0 mods ativos.
- O stderr do `zmod diff` contém uma linha de progresso sobre `agws-game.csv`, mas o exit code foi 0 e o resumo completo confirma as seis tabelas.
- Nenhum ZPK foi criado ou instalado; os packs ativos e a ISO não foram modificados.

Candidato consolidado privado:
- Draft integrado: `D:\\Zohar-MediaAudit\\ov10-integrated-1a94d947caf2427abd38f1e1bff2d693\\integrated-draft\\`
- Mod de validação gerado por `zmod diff`: `D:\\Zohar-MediaAudit\\ov10-integrated-1a94d947caf2427abd38f1e1bff2d693\\zmod-validation\\`
- Work root/logs: `D:\\Zohar-MediaAudit\\ov10-integrated-1a94d947caf2427abd38f1e1bff2d693\\`

Status: seis tabelas consolidadas e estruturalmente aceitas pelo ZMOD. Isso ainda não confirma apresentação visual/runtime in-game. O gate U.M.N. visual/runtime permanece obrigatório antes de qualquer ZPK final ou instalação; manter as oito recusas hide/lock sem importação e não retraduzir conteúdo que não esteja localizado na ISO.
## Novo marco — inventário global metadata-only da ISO X1 (26/12/2026)

Foi adicionada a ferramenta local `tools/translation/x1_disc_inventory.py` no commit `3ae43ba1184424937c37cc9b72a7da65f786369d`, com testes sintéticos em `tools/translation/test_x1_disc_inventory.py` e etapa dedicada no CI.

Escopo da varredura:
- Índice de arquivos e diretórios ISO9660 (caminhos, LBA e tamanhos).
- Todos os TOCs de todas as chains disponibilizadas pelo extractor (caminhos virtuais, chain, offset, tamanho armazenado, tamanho indicado pelo TOC e flag packed).
- Varredura da região além do volume ISO9660 para identificar limites de streams MPEG-2 da camada 1, sem extrair os vídeos.
- Classificação preliminar por extensão/família e cruzamento de cada caminho com os manifestos seletivos de identidade de texto/dados, visual e mídia já existentes.
- Manifesto JSON local com metadados e resumo TXT agregado. Nenhum conteúdo dos recursos, texto, imagem, áudio, vídeo ou bytes de arquivos é lido/exportado pela ferramenta; apenas diretórios ISO e bytes dos TOCs são lidos.

Hashes Git blob para execução pinada:
- `x1_disc_inventory.py`: `f6b04b94540797291a0a85b7bfb282ba362385a7`
- Dependência `x1_resource_identity_audit.py`: `652ba5e55374c2ba185abca5025258f1a54eb209`

CI #149 / run `51902189693`:
- Todos os testes Python de bridge, adapter, scene/data audit, novo disc inventory, resource identity, UML image audit e as duas validações PowerShell concluíram com sucesso.
- No momento deste registro, a etapa geral Configure da build ainda estava em andamento; o resultado final do workflow deve ser confirmado separadamente.
- A ferramenta não muda converter, runtime, ISO, packs ativos ou arquivos extraídos. O resultado detalhado deve permanecer local e não deve ser anexado, enviado ao GitHub ou compartilhado; somente linhas agregadas do console podem ser repassadas.

Próxima ação local: executar o scanner com o commit pinado e a dependência ao lado, usando a ISO PT-BR já registrada e `C:\\Users\\Yago\\Xenosaga1PythonExtractor`. Os relatórios ficam em uma nova pasta em `D:\\Zohar-MediaAudit`. A varredura é metadata-only e não cria ZPK.


## Resultado da execução local — inventário global da ISO X1 (26/12/2026)

O usuário executou com sucesso a ferramenta pinada no commit `3ae43ba1184424937c37cc9b72a7da65f786369d`, contra a ISO PT-BR local e o extractor já existente. Os dois hashes Git blob foram confirmados antes da execução.

Resultados observados no console:
- Schema: `x1-disc-inventory-v1`.
- ISO9660: 33 entradas, 32 arquivos e 1 diretório.
- TOCs das três chains: 9.188 entradas no total; 0 caminhos duplicados.
- Camada 1: região posterior ao volume ISO9660 com 4.214.226.944 bytes; 58 inícios candidatos alinhados a setor com assinatura MPEG-2 detectados pela heurística. Isso é evidência para triagem, não confirmação de 58 vídeos completos.
- Cruzamento de manifestos existentes: 931 entradas selecionadas pelo escopo texto/dados, 4.344 pelo escopo visual e 236 pelo escopo filmes/mídia; união coberta por ao menos um manifesto = 5.185; 4.003 fora dos manifestos seletivos atuais. Os escopos se sobrepõem, portanto os três números por escopo não devem ser somados para obter a união.
- `RESOURCE_PAYLOADS_READ=0`; nenhuma extração de recursos foi feita. A ISO permaneceu somente leitura; nenhum ZPK foi criado ou instalado.

Manifesto e resumo completos permanecem exclusivamente no computador do usuário:
- `D:\\Zohar-MediaAudit\\disc-inventory-d5b11a7debd74a49a4d62d2ef14867af\\output\\disc-inventory.json`
- `D:\\Zohar-MediaAudit\\disc-inventory-d5b11a7debd74a49a4d62d2ef14867af\\output\\disc-inventory-summary.txt`

Interpretação e próximo recorte:
- As 4.003 entradas fora dos manifestos não são automaticamente conteúdo sem localização; são recursos ainda não cobertos pelos levantamentos seletivos e precisam de triagem por extensão, família, diretório e formato real.
- O resumo local já contém contagens por extensão, família e diretório. A próxima análise deve separar primeiro os formatos conhecidos e os ainda não classificados, depois aprofundar containers/formatos que possam conter material textual ou visual.
- A contagem de 58 assinaturas MPEG-2 permanece heurística até que os limites/estruturas sejam correlacionados com parsers e evidências específicas, sem extrair ou distribuir mídia no repositório.
- Não solicitar nem publicar ISO, manifesto JSON, conteúdo de recursos, mídia, textos, CSVs extraídos ou relatórios privados. Para compartilhar progresso, usar somente estatísticas agregadas e não sensíveis.

CI #149 / run `51902189693`: no momento da execução local, os testes dedicados do inventário e das demais ferramentas de diagnóstico, bem como Configure, haviam passado; a etapa Build ainda estava em andamento. Não registrar CI como verde até confirmação do estado final.

## Local whole-disc inventory interpretation and metadata triage tool (26/12/2026)

The user supplied the count-only output from the local whole-disc metadata inventory. Recorded results:
- Image size: 8,470,298,624 bytes; ISO9660 volume ends at 4,256,071,680 bytes; post-volume region: 4,214,226,944 bytes.
- ISO9660: 33 entries (32 files, one directory).
- Archive TOCs: 3 chains, 9,188 entries (chain 0 = 8,573; chain 1 = 349; chain 2 = 266); 0 duplicate virtual paths; 2,168 TOC entries carry the packed flag.
- Existing selective manifests: text/data 931, visual 4,344, media 236; union covered 5,185; 4,003 outside the current selective manifests. Scope totals overlap and must not be added as though disjoint.
- Layer-1 MPEG-2 signature heuristic: 58 sector-aligned candidate stream starts in the 4,214,226,944-byte tail. This is not yet confirmation of 58 complete/usable videos.
- No resource payloads were read. ISO was not modified; no ZPK was created or installed.

The 1,748-entry unclassified family is extension-driven and should not be interpreted as 1,748 unknown localization resources. Repository source/documentation already identifies:
- .jnt: model skeleton/joint hierarchy (games/x1/convert/x1_model_forms.cpp, paired with .lex).
- .fpk: character motion/animation packs (games/x1/convert/x1_model_forms.cpp).
- .sed: sound-effect sequences; .smd: music sequences (docs/x1/sound.md and games/x1/convert/x1_sound_forms.cpp).
- .txt under data/scene: scene resource-loading scripts, determined by games/x1/src/main/res_get_path.c; data/umn/event*.txt is terminal guide text (games/x1/convert/x1_terminal_tables.cpp).
- .uml: terminal page files with a text section and embedded JPEG picture references (games/x1/convert/x1_terminal_tables.cpp).
- .bin is path-dependent: data tables, battle sound containers (data/yamamoto/snd/sed), battle map visual containers (data/yamamoto/map) and card-game visual containers (data/carddata) are distinct cases (games/x1/convert/x1_sound_forms.cpp, games/x1/convert/x1_table_forms.cpp, docs on files/resources and data tables).

The inventory extension counts list 760 .jnt, 290 .fpk, 284 .sed and 115 .smd: 1,449 entries in the prior unclassified bucket now have source-backed semantic roles. The remaining 299 are .id (209), .arc (77), .info (7), .r2d (4) and two extensionless entries; these remain candidates for format-signature and path-based review, not presumed text. The .txt total of 588 also needs a directory cross-tab before stating the exact split between scene resource scripts and guide files.

New metadata-only triage utility committed:
- Code commit: 800c184f95f24f64c7f96538d8d07348c1886794 — feat: add aggregate triage for X1 disc inventory.
- tools/translation/x1_disc_triage.py, blob c4c50a5f5e632f0ae6c8b8d5f37cd623cf46b804.
- tools/translation/test_x1_disc_triage.py, blob 50fa5808a79a6bf51257070304d176541fec3464.
- CI adds the synthetic triage test. The utility reads only the local metadata JSON and prints count aggregates by extension, directory, manifest scope and source-backed semantic hint. It never prints individual game-resource paths or reads resource payloads.
- CI #149 / run 51902189693 completed successfully, conclusion success, including Windows build and synthetic disc converter tests.
- CI #150 / run 51903689751 was in progress when this note was written. Do not claim it green until completed successfully.

Local reports remain on the user's machine. The next local action is to run the triage utility against the existing manifest JSON and share only the aggregate TXT/console output. Based on that cross-tab, review .id, .arc, .info, .r2d, extensionless resources and path-specific .bin/.dat groups before deciding whether any payload-level header scan is justified. Do not create a ZPK or modify installed packs during this audit phase.

## First aggregate triage results and corrected interpretation (26/12/2026)

The user ran x1_disc_triage.py against the local metadata inventory. The result repeated the union coverage: 9,188 entries, 5,185 covered by at least one selective manifest, 4,003 outside those current manifests.

Path-aware/source-backed interpretation:
- 568 data/scene/*.txt entries are scene resource-loading command scripts, not dialogue. 20 data/umn/event*.txt guide files are already covered.
- The visible dialogue and event messages of scenes live in .evt Java class volumes. Zohar has offline shown-string export/import support in games/x1/convert/x1_text_forms.cpp and x1_script_volume.cpp. All 567 scene .evt volumes and the two system/base volumes fall under the existing text/data identity selector; the prior 929-resource audit verified every selected resource byte-identical in the raw Zohar extraction.
- 209 .id files are all in data/map and describe collision/layout geometry and locators, not text (docs/x1/field.md).
- .jnt (760) is skeleton hierarchy, .fpk (290) animation/motion, .sed (284) sound-effect sequence, and .smd (115) music sequence. They are asset formats, not missing dialogue tables.
- The 1,748 entries labeled unclassified by the original extension-only family catalog therefore overstate unknown localization formats. Source-backed roles now account for .jnt/.fpk/.sed/.smd/.id; the remaining unknown-format set includes .arc (77), .info (7), .r2d (4), .new (1) and .rpl (1), plus path-dependent binary/data formats still to inspect.

Manifest coverage gaps exposed by the path-aware triage:
- .pss: 108 present; 103 selected by the current media manifest; 5 outside data/movie/mpeg2/*.pss. Need exact parent paths before widening media selection.
- data/carddata .bin: 24 present; 6 selected by data/carddata/*.bin; 18 uncovered. The current selector only matches direct children, so nested card asset containers need parent-path review.
- data/yamamoto includes 1,195 .bin files, including 535 battle sound containers and 55 battle map visual containers. The latter are already selected; sound containers and the remaining path groups are not language text.
- data/matumoto contains 84 .dat files outside the selected manifests. data/carddata contains two more .dat; path/function identification remains pending.

Correction to the previous summary note: the 299 residual entries are .id 209, .arc 77, .info 7, .r2d 4, .new 1 and .rpl 1. The earlier mention of two extensionless entries was an incorrect inference from the top-30 extension summary; the actual triage shows .new and .rpl, not extensionless entries.

Updated full-parent-path triage utility:
- Commit 5556c6bcf43685ab7f59524da9cc6696b5d41ab4.
- tools/translation/x1_disc_triage.py blob 25a52d5ffc503e78788d27a3e1bf25699584be18.
- tools/translation/test_x1_disc_triage.py blob 33744907b6be3b9839abb81e1a2ca8ded9a2300a.
- Adds full parent-directory + extension aggregates and source-backed hints for map .id and MPEG-2 .pss. It reads only the existing inventory JSON and never prints individual filenames or opens resource payloads.
- CI #151 / run 51904327584 was queued at the time this note was prepared; do not call it green until confirmed.

Next: run the revised tool against the existing local JSON, share only aggregate counts by full parent directory, then decide whether to extend media/visual manifest patterns to include the five PSS and 18 nested carddata BIN files. Do not widen patterns blindly and do not create/install a ZPK during this audit.

## Source-backed classification of residual formats and targeted identity selectors (26/12/2026)

Inspected Project Zohar source for the remaining Nisimori configuration formats and the card/battle resources found by the whole-disc inventory.

- `.r2d`: four names in `games/x1/src/ov12/rg_select_agws.c` (`agwsseltop.r2d`, `agwssel.r2d`, `wepseltop.r2d`, `wepsel.r2d`) are the AGWS character/weapon selection picture lists. `rg_piclist.c` reads serialized picture records with a 32-byte BXX picture name, X/Y position, alpha, dark and visibility fields, then resolves the picture by name. These are visual layout/placement records, not dialogue.
- `.rpl`: `games/x1/src/ov12/rg_effect_env.c` loads `particle_effect.rpl` from `data/nisimori` and resolves named particle-effect essence entries through `RgLinkData`. This is an effect-data container, not a dialogue table.
- Six `.info` names are source-backed: `rg_robot_spec.info` (robot-spec database), `rg_shot.info` (shot data), `rg_weapon.info` (weapon data), `rg_motion.info` (motion action/timing/character metadata), `rg_bg.info` (battle background geometry/assets/light/fog configuration), and `rg_camera.info` (battle camera configuration). Their parser call sites are in `rg_main.c`, `rg_motion_info_db.c`, `rg_battle_init.c`, `rg_battlemgr.c`, `rg_shot_db.c` and `rg_weapon_db.c`. The text reader is rooted at `data/nisimori` (`rg_read_text.c`). They store structured identifiers, resource refs and gameplay/render parameters; source review does not establish these as player-facing dialogue. The seventh inventory `.info` remains without a located source consumer.
- Still unclassified by source review: 84 `data/matumoto/*.dat` resources and one `data/carddata.new`. Do not infer text or irrelevance from extension.

Code commit `ecee02f69e28e33201ce21e0551e98d5bd686cad` updates `tools/translation/x1_resource_identity_audit.py` and its tests:
- Recursive card visual selection: `data/carddata/**.bin` now includes 18 nested XTX chains as well as six direct-child chains. The card loader source confirms `.bin` files hold concatenated XTX sets (`games/x1/port/x1_card_files.c`, `register_chain`).
- Media selection: `**.pss` includes all 108 MPEG-2 program streams, including five at `data/yamamoto/mv`; `**.ipu` and optional CAP remain included.
- A repeatable `--pattern GLOB` custom identity scope allows a narrow supplemental comparison and returns `AUDIT_RESULT: ALL_SELECTED_CUSTOM_SOURCES_BYTE_IDENTICAL` only when the requested ISO sources and raw pack files match with no missing, different, decode-error or duplicate entries.
- Helper blob `448609d201ea810bb5430794fcd14d43e7fe9be0`; test blob `48c9a0f250d6e44b1fd0d96b2795651c629fd48d`.
- CI #152 / run `51904921941` remained in progress at the documentation checkpoint; Python tests, manifest tests, PowerShell checks and Configure passed, Windows Build was still running. Do not mark CI green until the final workflow conclusion is success.

Next local gate after CI #152 succeeds: reuse the existing `main.zpk` read-only; extract only `data/carddata/**.bin` and `data/yamamoto/mv/*.pss` into a unique new D: raw directory; run the helper with those exact two repeated `--pattern` arguments. Inventory counts imply 24 card `.bin` files (six overlap the older visual gate; 18 are additional) and five PSS. No ISO conversion, full visual extraction, pack writing or installation is required.

## CI confirmation — recursive card/media identity selector update (26/12/2026)

CI #152 / run `51904921941`, commit `ecee02f69e28e33201ce21e0551e98d5bd686cad`, completed with conclusion `success`. Windows x86_64 job passed Configure, Build, `Test synthetic disc converters`, the Python diagnostics/identity-manifest tests (including the updated custom identity selectors), and the PowerShell 5.1 syntax/self-test steps. The release job was skipped by workflow policy; no release was published.

The targeted local supplemental identity audit is now unblocked. It should use the exact commit-pinned `x1_resource_identity_audit.py` blob `448609d201ea810bb5430794fcd14d43e7fe9be0`, active `main.zpk` read-only, and only these two patterns: `data/carddata/**.bin`, `data/yamamoto/mv/*.pss`. Keep all extracted resources/logs local; do not alter/install packs.

## Resultado local — auditoria incremental dos containers de cartas e PSS de batalha (26/12/2026)

O usuário executou a auditoria direcionada com a ferramenta pinada no commit `ecee02f69e28e33201ce21e0551e98d5bd686cad`; o hash Git blob do script foi confirmado antes da execução (`448609d201ea810bb5430794fcd14d43e7fe9be0`). O `zmod.exe` 0.4.2 usou o `main.zpk` instalado exclusivamente como fonte de leitura.

Escopo selecionado:
- `data/carddata/**.bin`: 24 containers de cartas, incluindo os 18 arquivos em subdiretórios que estavam fora do seletor antigo.
- `data/yamamoto/mv/*.pss`: cinco streams PSS de batalha que estavam fora do seletor de mídia anterior.
- Total da auditoria direcionada: 29 recursos-fonte selecionados.

Resultado do comparador ISO → extração raw do Zohar:
- Recursos selecionados na ISO: 29.
- Arquivos raw selecionados no Zohar: 29.
- Byte-identical: 29.
- Different bytes: 0.
- Missing from Zohar raw extraction: 0.
- Raw files without ISO entry: 0.
- Compressed entries with read/decode errors: 0.
- Duplicate ISO paths: 0.
- Duplicate raw paths: 0.
- Expected exact resources absent from ISO: 0.
- Wildcard patterns without ISO matches: 0.
- `AUDIT_COMPLETE: YES`; resultado final `ALL_SELECTED_CUSTOM_SOURCES_BYTE_IDENTICAL`.

A extração levou 93,3 segundos e reportou 141,5 MiB escritos durante a etapa; o diretório raw temporário foi removido automaticamente após a comparação limpa. Os logs locais permaneceram em `D:\\Zohar-MediaAudit\\identity-gap-422fb7cd41e143a5b063208f8109aa49\\logs`. A contagem física de arquivos na pasta raw durante a extração não altera o escopo: o comparador selecionou e validou os 29 caminhos-fonte esperados.

Consolidação com os marcos anteriores:
- Recursos visuais: 20.778 previamente idênticos + 18 containers aninhados adicionais = 20.796 recursos verificados.
- Mídia: 236 previamente idênticos + cinco PSS adicionais = 241 recursos verificados.
- Os seis containers carddata diretos e os 103 PSS anteriores já estavam contemplados nos respectivos resultados anteriores; os números adicionais acima representam somente as lacunas recém-cobertas.

Limites da conclusão:
- Este marco confirma identidade binária entre a ISO PT-BR e o raw pack atual para os 29 recursos selecionados; não comprova sozinho que todo recurso do disco esteja coberto por auditorias, nem que cada imagem/vídeo seja apresentado corretamente em runtime.
- O gate visual/runtime da U.M.N. permanece pendente e obrigatório.
- A ISO permaneceu somente leitura; o `main.zpk` não foi modificado; nenhum ZPK foi criado ou instalado.
- Nenhum dado extraído, conteúdo de jogo ou relatório local foi enviado ao repositório.

Próxima linha de investigação: continuar a classificação dos grupos restantes ainda sem cobertura seletiva, especialmente `data/matumoto/*.dat`, o `data/carddata.new`, o sétimo `.info` sem consumidor identificado e os `.arc` de `data/mtnpack`. Fazer revisão por caminho e consumidor no código antes de atribuir relevância textual/visual; não inferir lacuna de localização apenas pela extensão.

## Classificação adicional por consumidor — dados de campo, motion packs e carddata (26/12/2026)

Revisão complementar da documentação técnica do extractor e dos consumidores do código de Episode I:

- `data/matumoto/*.dat` (84 caminhos no inventário agregado): a documentação descreve `enemy.dat`, `spline.dat` e `MC_*.dat` como posicionamento, caminhos e movimento de inimigos de campo; o tour do extractor classifica a pasta como parâmetros de mapa por zona (88 arquivos totais na pasta, incluindo exemplos de teste). Não são tabelas de diálogo nem recursos de cena textual. Referências de código/documentação: `games/x1/src/main/matumoto_test.c` é somente stub; descrição técnica em Data tables of Episode I e A tour of the output.
- `data/mtnpack/*.arc` (77 caminhos no inventário agregado): o tour do extractor classifica `mtnpack/` como pacotes de movimento por cutscene, organizados em pares `SCE#####.arc` + `.fpk`. A referência de formatos identifica explicitamente 44 arquivos `mtnpack/*.arc` conhecidos como wrappers FL00 de dados de movimento, não classes Java. A contagem de 77 do inventário completo não coincide com o subconjunto de 44 explicitamente descrito no capítulo de formatos; manter essa diferença registrada e não declarar o total reconciliado até conferir distribuição por chain/caminho.
- `data/carddata/card.dat`: consumidor confirmado em `games/x1/src/ov10/card_play_sound1.c`, função `x1_CardDataLoad`. Cabeçalho contém contagem e tag de versão; tabela `CardDefinition` contém offsets para nome, caption e description. O teste `tests/test_x1_card_data.c` verifica 148 cartas, exemplos de nomes e captions presentes, e offsets de descrição nulos para os registros verificados. É, portanto, recurso de dados com strings player-facing e deve ser tratado separadamente das strings do overlay `card-game.csv` (416 linhas); a existência dessa CSV não prova cobertura de `card.dat`.
- O consumidor do card game carrega arquivos por nome abaixo de `data/carddata` através de `games/x1/port/x1_card_files.c`; a rotina registra twins para modelos LEX, texturas XTX e cadeias XTX dentro de BIN. A auditoria anterior de BIN não cobre automaticamente os dois caminhos `.dat`.
- A busca da branch em `tools/translation/` não encontrou adapter dedicado de extração/importação/round-trip para `card.dat` ou `deckdata.dat`; não presumir que os seis drafts de texto/tabelas existentes cobrem esses arquivos. Próxima revisão deve verificar os caminhos e o estado exato desses dois recursos na ISO e no raw `main.zpk`, preservando os bytes e usando somente os dados já localizados na ISO.
- `data/carddata/deckdata/*.dat` (um caminho no inventário) continua sem classificação de consumidor/estrutura pelo código do fork; não atribuir-lhe o formato de outra ferramenta ou patch sem validação independente.
- O caminho singular `data/carddata.new` permanece sem consumidor e sem classificação. Não confundir o sufixo `.new` deste caminho com arquivos temporários de rebuild gerados por ferramentas.
- O sétimo arquivo `.info` continua sem consumidor identificado; os seis nomes já conhecidos permanecem dados/configurações do minijogo A.G.W.S., sem evidência de diálogo player-facing.

Os dados da ISO continuam somente leitura. Esta classificação veio de código/documentação; nenhuma leitura de payload da ISO foi executada pelo assistente e nenhum conteúdo do jogo foi enviado ao repositório. A próxima auditoria local deve ser read-only e comparar os caminhos `matumoto`, `mtnpack`, `nisimori/*.info`, os arquivos `.dat` de `carddata` e `data/carddata.new` entre a ISO e o raw do `main.zpk`, sem criar ou instalar ZPK.



### 26/12/2026 — Auditoria suplementar de identidade X1: 171/171 recursos preservados

#### Resultado local confirmado pelo usuário

Foi concluída a comparação somente leitura entre a ISO PT-BR de Episode I e a extração raw do `main.zpk` existente para cinco grupos que ainda não estavam cobertos pelos manifestos seletivos anteriores:

- `data/matumoto/**/*.dat`: 84 recursos de parâmetros de mapas de campo.
- `data/mtnpack/**/*.arc`: 77 pacotes de movimento de cutscenes.
- `data/nisimori/**/*.info`: sete arquivos de configuração do minigame A.G.W.S.
- `data/carddata/**/*.dat`: dois arquivos de dados do card game.
- `data/carddata.new`: um recurso separado.

Resultado agregado:
- ISO selecionada: 171.
- Raw do Zohar: 171.
- Byte-identical: **171**.
- Diferentes: 0.
- Ausentes no raw: 0.
- Raw-only: 0.
- Erros de leitura/decodificação: 0.
- Duplicatas nos caminhos ISO/raw: 0.
- Padrões obrigatórios sem correspondência: 0.
- Auditoria completa: sim.

A extração raw temporária foi removida depois da comparação limpa. O relatório e os logs ficaram somente na máquina do usuário. ISO e packs ativos permaneceram somente leitura; nenhum ZPK foi criado/instalado e nenhum recurso protegido foi enviado ao GitHub.

#### Interpretação técnica — preservação não equivale a localização

A revisão de consumidores do port separa os grupos:
- `matumoto/*.dat` são parâmetros de mapas/posicionamento/movimento de inimigos; não são diálogo.
- `mtnpack/*.arc` são pacotes de movimento de cutscenes. A contagem do inventário (77) ainda difere do subconjunto de 44 wrappers FL00 descrito na referência antiga de formatos; manter essa diferença explícita até reconciliar os caminhos/chains.
- Os sete `.info` são configurações estruturadas do A.G.W.S.; seis consumidores estão identificados e um permanece sem consumidor localizado.
- `data/carddata/card.dat` é um recurso próprio de dados do card game. O runtime `x1_CardDataLoad` lê cabeçalho, tag e 148 registros `CardDefinition`; os registros contêm offsets de nomes, captions e descrições. Os nomes/captions são apresentados ao jogador. Esse recurso é distinto de `text/card-game.csv` (catálogo de texto do overlay OV10).
- O teste de código `tests/test_x1_card_data.c` documenta o layout esperado e verifica nomes/captions em sua fixture/test environment, mas isso não substitui uma medição do conteúdo linguístico da ISO local. O resultado 171/171 comprova que os bytes de `card.dat` foram preservados, não que os nomes/captions estejam em PT-BR.
- `data/carddata/deckdata/*.dat` permanece sem parser/consumidor confirmado; `data/carddata.new` também continua sem consumidor conhecido. Não inferir seu significado apenas pela extensão.

Nenhum texto desses recursos foi extraído para o GitHub ou compartilhado. Não criar tradução nova nem reescrever `card.dat` sem evidência direta de uma variante PT-BR na ISO e de como o runtime deve consumi-la.

### 26/12/2026 — Porte seletivo do upstream Project Zohar 0.4.3

#### Verificação de upstream

- Release mais recente confirmada: [Project Zohar 0.4.3](https://github.com/OpokXeno/project-zohar/releases/tag/0.4.3), publicada em 25/12/2026.
- Upstream `main`: `86cafef3273c5b1a5d5893cb112c345bb9491df3`.
- A tag 0.4.2 estava em `b9614546a4ea3404fe13d57d6652da23225e16a6`; foram revisados os 12 commits posteriores.
- O fork já continha as mudanças relevantes do 0.4.2 verificadas anteriormente. Entre as mudanças 0.4.3 foram selecionadas as que afetam Episode I, o renderer compartilhado ou a estabilidade geral. Correções exclusivas de Episode II/III não foram copiadas.

#### Commit aplicado ao fork

- Commit: `0e149a785a8e1a12409cbad8ccfcdfe0564c0ce3`
- Mensagem: `port: bring relevant Project Zohar 0.4.3 X1 and renderer updates`
- Branch: `work/ptbr-compat`.
- 24 arquivos atualizados a partir dos commits upstream correspondentes. Nota de revisão posterior: a primeira verificação de igualdade de alguns arquivos comuns usou um campo de hash ausente e, portanto, não era prova suficiente de identidade; a revisão correta contra o HEAD anterior da branch foi feita depois e está registrada abaixo.
- Incluído:
  - bump de versão para 0.4.3;
  - limites de iteração nos loops de ajuste `sf_div`/`sf_sqrt` do shader WGSL, evitando loops de refinamento sem limite no caminho GPU;
  - ampliação do aquecimento de pipelines de desenho para reduzir compilações/pausas durante frames posteriores ao warm-up, incluindo estados relevantes ao renderer de Episode I;
  - correção de Episode I em `games/x1/src/main/jnt.c`: ao abortar o cálculo da junta de um ator oculto, preservar a matriz identidade do root em vez de copiar a matriz anterior. O teste de ator correspondente foi atualizado;
  - opção compartilhada `video.cutscene_aspect` (match/4:3/16:10/16:9/21:9/32:9), com detecção de cutscene in-engine em X1, X2 e X3, configuração e documentação. Filmes pré-renderizados continuam fora dessa troca.
- Não incluído:
  - alterações específicas de sombras, áudio, scissor/menu, quebra de objetos e cache de modelos de X2/X3 sem relação com o escopo atual;
  - qualquer dado de jogo, ISO, string extraída, pack ou asset.
- `recomplauncher.json` continua marcado como `Project Zohar PT-BR (Local)`, apontando ao fork e destinado somente à biblioteca local. Nenhuma publicação no catálogo público ou GitHub Release foi feita.

#### CI #153 — ainda não registrar como verde

- Workflow: [run #153](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51913694573), ID `51913694573`.
- Commit testado: `0e149a785a8e1a12409cbad8ccfcdfe0564c0ce3`.
- As suítes Python de bridge/adaptador/auditoria de cena/inventário/triage/identidade/U.M.N. passaram.
- As duas verificações PowerShell 5.1 passaram.
- Instalação de ferramentas Windows e restore da biblioteca de vídeo passaram.
- CMake Configure terminou com sucesso.
- No momento deste registro, o Build Windows ainda estava `in_progress`; CTest, geração e upload do pacote ainda não tinham conclusão.
- **Não** considerar a atualização 0.4.3 aprovada até o workflow terminar `completed/success`, conferir o Build e executar os testes selecionados. Não usar artefato antes disso.

#### Estado de branch

- Após o porte, `work/ptbr-compat` está **389 commits à frente e 0 atrás** da `main` do fork.
- Merge-base continua `edad942ec37448c0740d9e282a8aaea24f88583e`.
- Comparação com upstream `main` agora mostra o fork 389 commits à frente / 19 atrás, resultado esperado de uma branch de trabalho divergente; não executar merge ou rebase.
- Nenhuma escrita foi feita em `main` ou no repositório `OpokXeno/project-zohar`. Não houve force-push, alteração de base ou release pública.

#### Próximas ações

1. Confirmar o resultado completo da CI #153. Se houver falha, ler o log Windows e corrigir a causa real; não fazer retry cego.
2. A nova opção `video.cutscene_aspect` possui cobertura em `tests/test_settings.cpp`, mas o regex selecionado do CTest no workflow atual não inclui `test_settings` nem `test_settings_rows`. Corrigir a seleção para executar esses testes em uma CI subsequente, sem cancelar a execução #153 em andamento.
3. Incorporar os cinco padrões de recursos já auditados (matumoto, mtnpack, nisimori info, carddata dat e carddata.new) ao manifesto padrão de identidade `RESOURCE_PATTERNS`, com testes sintéticos de inclusão/exclusão por caminho e documentação. Isso fará a comparação 171/171 parte das auditorias futuras sem exigir um escopo custom manual.
4. Manter `card.dat` separado do catálogo OV10; qualquer análise de tradução deve partir da evidência da ISO local, nunca da tradução inferida pelo assistente. Não alterar o recurso na etapa de inventário.
5. Continuar com o gate U.M.N. de renderização em perfil portátil separado. A identidade binária dos recursos e os testes sintéticos do resolvedor não substituem o teste visual in-game. Não gerar/instalar ZPK final antes de fechar esse gate e obter aprovação do usuário.

A ISO e os packs instalados continuam intocados. Nenhum ZPK foi criado ou instalado neste bloco. Nenhum arquivo de jogo, texto extraído, imagem, vídeo, pack ou relatório privado foi enviado ao repositório.


### 26/12/2026 — CI #153 falhou no Build; porte de cutscene corrigido para preservar divergências locais

#### Resultado real da CI #153

- Workflow [#153](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51913694573), commit `0e149a785a8e1a12409cbad8ccfcdfe0564c0ce3): **completed / failure**.
- Todas as auditorias Python, checks PowerShell 5.1, instalação de ferramentas Windows, restore de biblioteca e CMake Configure passaram.
- O Build chegou a aproximadamente 2.117/2.466 tarefas e falhou ao compilar `app/session.cpp`.
- Erros reais:
  - `zdbg_overlay_wants_text_input`: identificador não declarado; o header do fork declara `zdbg_overlay_takes_input`.
  - `zdbg_overlay_set_nav_focus`: identificador não declarado.
- Por causa da falha, CTest não foi executado; nenhum archive/artifact foi criado. Esta execução não conta como aprovação da versão 0.4.3.

#### Causa-raiz e comparação correta de blobs

A falha veio do fato de que três arquivos não eram iguais no HEAD anterior do fork e no pai upstream usado como base de certos arquivos da release 0.4.3:
- `app/session.cpp`: o fork tinha 98.386 bytes / blob `56a0d9fe...`; o pai upstream tinha 98.777 bytes / blob `4bb822ef...`. O arquivo inteiro do pai continha chamadas de navegação do overlay que dependem de APIs que não existem no fork.
- `app/lang/en.toml`: o fork tinha 273.242 bytes / blob `1ccdad8d...`; o pai upstream tinha 273.694 bytes / blob `682e15d8...`. O fork contém entradas locais adicionais.
- `app/lang/es.toml`: o fork tinha 297.087 bytes / blob `96620ea1...`; o pai upstream tinha 297.559 bytes / blob `7e569fcd...`. O fork contém entradas locais adicionais.

Os demais arquivos do porte foram comparados corretamente contra seus respectivos pais upstream: `base/render/gpu/zr_gpu.cpp`, `soft_float.wgsl`, `games/x1/src/main/jnt.c`, `tests/test_x1_actor.c`, `app/launcher/settings_rows.cpp`, `app/settings/display.cpp/.h`, `base/include/zohar/zgame.h`, `base/infra/cfg/zsettings.cpp`, `docs/guide/running.md`, os headers/callbacks X1/X2/X3 e `tests/test_settings.cpp` eram idênticos. `CMakeLists.txt` diferia apenas pelo bump de versão esperado.

#### Correção publicada

- Novo commit: `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`.
- Em `app/session.cpp`, restaurei o arquivo exato do HEAD anterior do fork e inseri somente as duas linhas do hook `in_cutscene_view` / `display_set_cutscene_active` no loop principal. Nenhuma chamada de navegação do overlay foi portada.
- Em `app/lang/en.toml` e `app/lang/es.toml`, restaurei integralmente os catálogos do fork e inseri somente as oito novas chaves de `video.cutscene_aspect` antes das opções de largura da interface.
- Verificação pós-correção do branch: `session.cpp` contém exatamente uma chamada `display_set_cutscene_active`, mantém as duas ocorrências preexistentes de `zdbg_freecam_turn` e não contém `zdbg_overlay_wants_text_input` nem `zdbg_overlay_set_nav_focus`. Ambos os catálogos contêm oito chaves de cutscene e preservam a seção `interface_width`.
- O mesmo commit incorpora a auditoria suplementar de 171 recursos ao manifesto padrão `RESOURCE_PATTERNS`, testes sintéticos de inclusão/exclusão e documentação. O regex do CTest agora seleciona `test_settings` e `test_settings_rows`, para exercitar a nova configuração da tela e sua linha no launcher.
- A branch foi atualizada com fast-forward e lease de `b2c01d86d551bd6fdb20744e6d92687ba8469600`; não houve force-push, merge ou rebase.

#### CI #154 — correção ainda pendente

- Workflow [#154](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51914880003), commit `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c).
- A execução está em andamento. Não contar como verde até que as verificações Python, PowerShell, Configure, Build, CTest (incluindo `test_settings` e `test_settings_rows`) e archive/upload terminem com sucesso.
- O teste `test_x1_actor` é registrado somente no conjunto de testes com linker GNU e não está no job Windows atual. A compilação Windows cobre `jnt.c`, mas a nova asserção do harness C ainda não foi executada nessa pipeline. Não afirmar que esse teste passou.

Não houve alteração na ISO ou nos packs ativos, nem criação/instalação de ZPK. Nenhum recurso, texto ou asset de jogo foi adicionado ao fork.

### 26/12/2026 — Verificação estática da cobertura dos testes de proporção de cutscene

Revisão direta das fixtures e da configuração CMake no commit de código `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`:

- `tests/test_settings.cpp` registra `video.cutscene_aspect` no grupo `display/picture`, confirma o padrão `match` e os nomes de enumeração `4:3`, `16:9` e `32:9`. Também verifica o cálculo de apresentação: a proporção de gameplay permanece 21:9, `match` mantém a proporção da janela durante a cutscene, a opção 4:3 muda o cálculo somente durante a cutscene e 16:9 produz a largura correspondente.
- `app/launcher/settings_rows.cpp` inclui explicitamente `video.cutscene_aspect` na lista da seção de imagem.
- `tests/test_settings_rows.cpp` não contém um caso nominal dedicado a essa chave, mas executa uma auditoria genérica de todas as opções registradas/listadas: cada opção visível deve aparecer exatamente uma vez e toda linha precisa ter nome; linhas de valor também precisam produzir valor não vazio. Assim, cobre a presença e integridade da linha de cutscene por meio da regra geral, não por uma asserção específica com `row_of("video.cutscene_aspect")`.
- `tests/CMakeLists.txt` registra os dois executáveis como testes CTest; o regex do workflow seleciona ambos. A execução CI #154 ainda precisa confirmar que foram compilados e executados de fato.

#### Estado da CI #154 nesta revisão

- [Workflow #154](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51914880003), commit `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`: API ainda informa `in_progress`.
- O job `windows-x86_64` continua com o passo `Build` ativo; `Test synthetic disc converters`, `Release archive` e `Keep the release archive` ainda aparecem como pendentes.
- O endpoint de artefatos retorna lista vazia. Portanto, ainda não há binário/arquivo CI para inspecionar ou usar em perfil portátil.
- Nenhuma conclusão adicional de build, CTest, runtime ou pacote é afirmada. Não cancelar nem relançar a execução enquanto ela permanecer ativa sem diagnóstico de falha.

A próxima etapa técnica permanece: receber o resultado final da CI; inspecionar o artefato Windows se houver sucesso; então preparar o perfil local isolado para conversão/teste visual U.M.N. O gate visual/runtime continua obrigatório. Nenhum ZPK final deve ser criado/instalado antes da validação e aprovação do usuário.

### 26/12/2026 — CI #154 aprovada; pacote Windows 0.4.3 inspecionado

#### Resultado final da pipeline

- Workflow [#154](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/51914880003), run ID `51914880003`, commit de código `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`: **completed / success**.
- Job `windows-x86_64` (`160508333735`): sucesso.
- CMake Configure e Build Windows concluíram com sucesso; o build atingiu a última tarefa `2466/2466`.
- Todas as sete suítes Python passaram, assim como os dois checks PowerShell 5.1. Instalação de ferramentas, restore da dependência de vídeo e Configure passaram.
- O CTest selecionou 15 testes: **13 Passed, 2 Skipped, 0 Failed**. Resultados individuais:
  - Passed: `test_x1_uml_picture_resolver`, `test_settings`, `test_settings_rows`, `test_zmod_tool`, `test_zv_filter`, `package_archive`, `legal_scan_archive`, `test_x1_gsmem`, `test_x1_render_pack`, `test_x1_texture_twin`, `test_x1_convert`, `test_game_convert`, `test_x1_fixed_text_tables`.
  - Skipped: `test_text_forms` e `test_zr_image_replace_default`. A saída resumida reportou `100% tests passed, 0 tests failed out of 15`; manter os dois skips explícitos, sem convertê-los em aprovação executada.
- A etapa `Release archive` e o upload do artefato concluíram com sucesso.
- O job `release` foi skipped; não houve criação de GitHub Release pública nem publicação de versão.

#### Artefato Windows e integridade

- Artefato Actions: `zohar-windows-x86_64`, ID `17899074301`, 33.079.398 bytes.
- SHA-256 do ZIP externo do Actions: `ae460913a5920550672a202e30e98e5f4045fe2ad1fde1edda4fe4f0626a5999`.
- O ZIP externo do Actions contém apenas o pacote interno `zohar-0.4.3-windows-x86_64.zip`; o pacote interno foi extraído para inspeção e seu SHA-256 é `03c0ce8d045ab0508c50561ce4bf638a4da8088c0b872ed8543d9ef24ac8fe46`.
- O ZIP interno contém uma única pasta raiz `zohar-0.4.3-windows-x86_64/`, 91 entradas e nenhuma segunda archive aninhada. O teste CRC do ZIP terminou sem erro.
- Contém `zohar.exe`, `zconv.exe`, `zmod.exe`, DLLs, UI, fontes, licenças e os três descritores de projeto `x1.project.zpk`, `x2.project.zpk`, `x3.project.zpk`.
- Os três executáveis principais foram inspecionados estruturalmente como PE32+ x86-64 (machine `0x8664`, optional header `0x20b`). `zohar.exe` é GUI; `zconv.exe` e `zmod.exe` são console.
- `recomplauncher.json` mantém o nome `Project Zohar PT-BR (Local)` e o repositório `mYagoSec/project-zohar-ptbr`.
- Não há ISO, `main.zpk`, `render.zpk`, `.chd`, `.ipu`, `.pss` ou payload de jogo no pacote. Os arquivos `*.project.zpk` são descritores/projeto do programa, não os packs de jogo do usuário. O README do pacote também declara que não há game data incluído.
- O pacote interno não contém `portable.txt`; isso é intencional para o teste planejado, pois o arranque usará `--data-dir` explícito e `--pack` apontando para a conversão isolada.

#### O que a aprovação cobre — e o que não cobre

- A integração 0.4.3 corrigida passou compilação e os testes Windows selecionados, incluindo a configuração `video.cutscene_aspect`, sua linha no launcher, os conversores sintéticos e os testes de pack/render.
- `test_x1_actor` continua fora deste job: sua fixture/harness com linker GNU não é registrada na configuração Windows atual. A compilação de `jnt.c` não equivale à execução da nova asserção de ator.
- A inspeção do pacote foi estática em ambiente Linux; não executei os binários Windows neste ambiente. Ainda falta validar a inicialização e a aparência real no computador Windows do usuário.
- A CI não criou nem instalou ZPK com dados da ISO do usuário. O teste U.M.N. visual/runtime permanece obrigatório, incluindo imagens JPEG diretas/vizinhas/APP13, páginas com RST0 e os grupos de hash já inventariados.
- Nenhum conteúdo de jogo, ISO, pack convertido, imagem, vídeo ou relatório privado foi enviado ao GitHub. Nenhuma release pública foi publicada.

#### Próxima etapa

1. Usar o ZIP interno Windows 0.4.3, com uma única extração para a pasta raiz acima.
2. Em PowerShell 5.1 no Windows do usuário, verificar os caminhos locais da ISO, do extractor, do checkout do fork e dos executáveis do pacote; confirmar pelo menos 16 GB livres no destino escolhido.
3. Executar `x1_visual_preservation_audit.ps1` em um `WorkRoot` novo, usando o `zconv.exe`/`zmod.exe` deste pacote. A conversão, os raw extracts e os logs devem ficar somente nesse WorkRoot; a ISO, `%APPDATA%\\zohar` e packs ativos continuam somente leitura.
4. Após a auditoria binária limpa, iniciar `zohar.exe` com `--game x1`, `--data-dir` para perfil novo e `--pack` para o `main.zpk` isolado. Conferir que o `render.zpk` correspondente está ao lado. Não usar o perfil ativo.
5. Fechar o gate visual/runtime da U.M.N. e testar também a opção de proporção em cutscene in-engine. Só depois dessa validação e de autorização explícita considerar qualquer mod ZPK final.

Não houve instalação local, conversão adicional da ISO, criação de mod ZPK ou alteração de `%APPDATA%\\zohar` neste bloco.

### 26/12/2026 — Observações do segundo teste local do Episode I (build Windows 0.4.3)

#### Escopo real do teste relatado pelo usuário

O usuário informa que testou o programa somente duas vezes até agora: na primeira build anteriormente entregue e na build Windows 0.4.3 desta rodada. Em ambos os testes, a cobertura linguística percebida foi praticamente a mesma. Não houve comparação A/B controlada por screenshots/logs; portanto, nenhuma pequena diferença pode ser atribuída com segurança ao commit 0.4.3.

O teste atual foi curto: o usuário pulou rapidamente a maior parte das cutscenes, avançou até terminar o primeiro combate e chegar à primeira área/campo. O relato é uma amostra inicial, não uma auditoria de tradução nem uma declaração de cobertura completa.

Observado em português:
- Cutscenes/vídeos que o usuário viu.
- Menu inicial e a imagem/tela de apresentação que menciona a equipe/tradução.
- Diálogos vistos até o ponto alcançado.
- O rótulo **“Crítico”** em uma ocorrência na batalha.
- Um segundo rótulo pequeno na parte inferior da tela de combate, ainda não lembrado/identificado.

Observado em inglês:
- Menu interno do jogo (páginas abertas durante gameplay).
- Mensagem/indicação exibida ao pausar.
- Resultado/settlement exibido depois do combate.
- Estatísticas/indicadores durante a batalha, segundo lembrança incerta.
- Nomes de ataques, também com dúvida se a tradução original escolheu preservá-los.

O usuário também recorda ter visto uma indicação semelhante a “PE”/“pé” em um dos painéis, mas não consegue identificar a string nem confirmar a língua. Não classificar esse fragmento como tradução ou como erro até haver uma captura/nome exato.

#### Interpretação técnica e limites

A build 0.4.3 que foi testada é, neste marco, uma atualização do programa/engine e não uma nova edição de localização PT-BR. O porte incluiu mudanças de renderer, GPU, ator X1 e proporção de cutscene; nenhum catálogo de tradução ou conteúdo PT-BR específico foi adicionado nesse porte. Portanto, a semelhança percebida com a primeira build é esperada e não demonstra regressão nem progresso de tradução entre as duas.

Episode I mantém texto em famílias diferentes:
- Os diálogos de cenas/eventos estão nas tabelas de volumes de cena (483 CSVs, 9.615 linhas no catálogo do projeto) e em `scripts/system.csv`.
- `text/menus.csv` representa o programa principal (MAIN): 685 entradas para menus, tela de salvamento e mensagens de campo.
- `text/battle.csv` representa OV01: 1.254 entradas para nomes de éter, técnicas e inimigos, além de mensagens de batalha.
- `text/title-and-terminal.csv` representa OV02 (título e terminal); outras famílias são OV10 `card-game.csv`, OV11 `casino.csv` e OV12 `agws-game.csv`.
- A documentação separa explicitamente nomes de itens, armas, munições, acessórios, éteres, skills, técnicas, personagens e inimigos das tabelas binárias de parâmetros de batalha: os nomes vêm das tabelas de texto do programa (`ov01.en.txt`) e são alterados em `battle.csv`. Os CSVs `tables/battle/*.csv` alteram parâmetros de gameplay, não os nomes apresentados na interface.
- Os nomes de comandos de batalha e valores de status também usam uma fonte própria de batalha; patches de glyphs das fontes normais não cobrem automaticamente esse caso. A ocorrência “Crítico” não basta para concluir que a família inteira de status/nomes esteja localizada.
- A documentação técnica do mapa OV12 menciona um subconjunto de labels relacionados a pausa/hard mode e AGWS em `agws-game.csv`, mas ainda é necessário identificar a mensagem exata de pausa vista pelo usuário antes de vinculá-la a essa tabela. A tela de settlement é implementada em `result.c`; o catálogo exato de cada label visível deve ser confirmado pela chave/consumer antes de propor alterações.
- A imagem inicial e os vídeos/cutscenes podem trazer texto incorporado aos próprios assets; isso é distinto dos catálogos de texto de menus e batalha.

Os catálogos e bridges do projeto representam a infraestrutura/mapeamento disponível, não uma garantia de que todas as linhas PT-BR da ISO local já foram transformadas num mod e demonstradas em runtime. Os testes automatizados sintéticos não provam, sozinhos, que cada texto PT-BR está sendo mostrado na ISO do usuário.

#### Consequência para o plano

1. Tratar menu interno, settlement e mensagens de batalha como lacunas de localização prioritárias para diagnóstico, sem criar traduções novas nem presumir a intenção original do patch PT-BR.
2. Auditar MAIN/`menus.csv` e OV01/`battle.csv` contra a ISO PT-BR do usuário, com IDs/consumidores e comparação local; confirmar também a origem exata da mensagem de pausa e do label “Crítico”.
3. Antes de editar, verificar se a tradução existe na ISO nos scripts, nos text tables executáveis ou em data tables; não substituir nomes de ataques por traduções inventadas e não considerar a permanência em inglês automaticamente um erro sem evidência da fonte PT-BR.
4. Em uma próxima rodada curta de gameplay, registrar somente o nome exato ou uma captura local dos dois rótulos inferiores/“PE” e uma captura da mensagem de pausa/settlement. Nunca enviar imagens/strings/relatórios extraídos da ISO ao GitHub; compartilhar apenas descrições ou IDs sem payload.
5. Continuar o gate U.M.N. visual/runtime separado. Não preparar/instalar mod ZPK final antes de a origem das strings e a validação visual estarem demonstradas e o usuário aprovar.

Nenhuma mudança de código, ISO, pack ativo ou perfil de jogo foi feita durante o registro dessas observações.



### 26/12/2026 — inspeção visual do U.M.N., mapeamento OV02 e auditoria local

#### Observação de runtime fornecida pelo usuário

Depois de iniciar o Episode I a partir da conversão e do perfil isolados da auditoria visual, o usuário avançou até a primeira batalha e abriu o U.M.N. O usuário nunca havia jogado Xenosaga; a inspeção foi guiada pelo conteúdo que encontrou naturalmente no terminal.

- Os rótulos/controles da interface do U.M.N. continuam em inglês: opções e comandos como "Plugin Mode", "Mail", "Query", "History", "Download", "Cancel", "Menu", além de estados como "New"/"Old" e "No attachments".
- Ao abrir as entradas, o conteúdo dos e-mails que estavam disponíveis nessa partida apareceu em português. O usuário também abriu instruções sobre ataques Tech; descrições, explicações e diagramas/imagens associados apareceram em PT-BR.
- O usuário relatou que as páginas/imagens que abriu estavam visualmente corretas e bem apresentadas, sem imagens quebradas. Isso é uma observação de amostra, não uma inspeção de todas as 326 páginas ou de todos os e-mails disponíveis no jogo.
- A interface fixa e o conteúdo de páginas/e-mails não são a mesma origem: a primeira vem do catálogo de texto do programa no overlay OV02; o segundo vem das tabelas binárias/dados do terminal (tables/terminal/* e recursos UML). Não substituir as tabelas de conteúdo já confirmadas em português ao corrigir os rótulos da interface.

#### Diagnóstico do código

- A documentação técnica identifica text/title-and-terminal.csv como a tabela dos 104 textos de programa associados ao overlay 2 (título/instalação/U.M.N.). O conteúdo dos e-mails, páginas, palavras-chave, lista de plug-ins, árvore de e-mails e guia é exportado separadamente como tabelas de dados.
- As chaves de topo já identificadas incluem top_menu_plugin_title, top_menu_mail_title e top_menu_*_help; as labels de correio incluem mail_path_*, mail_*_label, mail_*_help_text, mail_old_prefix_text, mail_new_prefix_text e mail_no_attachments_text.
- O bridge OV02 anterior correlacionava 45 slots de arrays/scalars const char * explicitamente registrados. Porém, ele excluía as três estruturas de um único membro usadas por tsk_umn_mail_pas.c: x1_mailInfoCaptionTexts, x1_mailMenuHelpTexts e x1_mailReplyCaptionTexts, que contêm mais 17 ponteiros estáticos de texto e têm registros X1_TEXT_POINTER_CELL explícitos. Essa exclusão deixava de fora estados/anotações do correio, como prefixos de estado, "No attachments", ajuda das ações e textos de confirmação/resposta.
- Foi preparada uma ampliação de tools/translation/x1_ovl_table_bridge.py para incluir esses 17 slots somente quando a declaração C comprova que a estrutura contém exclusivamente um array fixo const char *text[N], o inicializador preenche todas as posições e cada posição concorda com o respectivo X1_TEXT_POINTER_CELL. Layouts com membros extras, contagem divergente, slots ausentes ou chaves em conflito são recusados; X1_TEXT_ARRAY_CELL (buffers mutáveis) permanece fora do mapa.
- O total estrutural passou de 45 para 62 slots registrados. A CI #155 (run 51979197280), sobre o commit 60796b0851c0904515e9b6888a726f926d197578, concluiu com sucesso: as suítes Python, Configure, Build e testes de conversores sintéticos passaram. A CI validou a expansão das três estruturas e os testes de rejeição de divergências. Ainda não houve importação de strings da ISO local nem geração de mod.
- Mesmo com 62 slots, o mapeamento não cobre automaticamente os 104 textos da tabela inteira. Itens restantes, buffers mutáveis e strings sem mapeamento comprovado continuam pendentes até haver correlação exata com a ISO.

#### Mapeamento dos buffers fixos e fechamento da CI #158

- Além dos 62 slots de ponteiros estáticos e das oito funções de chave única, o bridge passou a reconhecer buffers de caracteres com declaração fixa `char/unsigned char owner[N] = X1_TEXT_ARRAY(X1_TEXT_OV02_KEY)` e registro `X1_TEXT_ARRAY_CELL(owner, X1_TEXT_OV02_KEY)` no mesmo arquivo. O owner e a chave precisam concordar; owner duplicado, registro sem declaração correspondente, tamanho inválido ou divergência de chave são recusados.
- Cinco owners simples foram identificados na fonte: `sikaku_1` → `tsk_umn_mail_pas_sikaku_1`; `text_2` → `tsk_umn_mail_pas_text_2`; `x1_mailHistoryCaption` → `mail_history_caption`; `msg00_1_00A10C48` → `tsk_umn_plugin_pas_msg00_1_00_a10_c48`; `msg00_4` → `umn_guno_data_base_get_msg00_4`. O mapeamento de cada owner só será aceito quando o dump da ISO tiver exatamente uma linha para aquele owner. A ordem que representa offset de instrução nunca é interpretada como índice de array.
- `x1_mailSetCancelCaption` e `x1_mailReplyBackCaption` continuam fora do mapa importável automático. O código as declara como buffers mutáveis e comenta que o ex-window altera bytes de cor em posições fixas; é necessário provar o layout/offset dos textos traduzidos antes de substituir essas legendas.
- A CI #157 (run 51982425779, commit `f62b3c3f0c3104ad14e75fd4962ba391a27b9de5`) encontrou dois problemas nos testes do bridge: aliases do grupo eram validados antes de passar os mapas de owner de função/array no teste legado, e a contagem de linhas não normalizava o alias antes de contar. A correção foi registrada no commit `cd0c3793c68881bda719a7709f181bfe68b7f105`.
- A CI #158 (run 51982641092), sobre `cd0c3793c68881bda719a7709f181bfe68b7f105`, concluiu com sucesso: os testes Python (incluindo os 57 testes do bridge), checks de sintaxe/segurança PowerShell 5.1, Configure, Build Windows, testes dos conversores sintéticos e geração/armazenamento do arquivo ZIP interno. Nenhuma GitHub Release pública foi criada.
- Depois do commit #158, o runner local foi endurecido: as operações `zmod extract/diff/check` usam `WorkRoot\\zmod-profile`, distinto do perfil `runtime-profile` que o usuário deixou aberto, e iniciam com `WorkingDirectory=BuildRoot` para resolver dependências/arquivos relativos ao executável. Essa mudança está no commit `a7a8d25afcba6188a26d19287640053d5b285bcf`; a CI #159 (run 51984053837) concluiu com sucesso nesse commit: bridge/adaptor Python, checks de sintaxe/segurança PowerShell 5.1, Configure, Build Windows, conversores sintéticos e ZIP interno passaram. Nenhuma GitHub Release pública foi criada.
- O runner chama processos nativos por `System.Diagnostics.Process`, lê stdout/stderr separadamente e grava as saídas completas em logs locais. O console mostra contagens e estados, não linhas de texto extraídas. Não chama Git, não inicia/fecha `zohar.exe`, não instala mod, não chama `zmod pack`, não cria ZPK e não escreve na ISO, em packs convertidos ou no perfil de jogo ativo.
- O runner lê a ISO em modo somente leitura via `txfam_ovl.py dump`; correlaciona as linhas com as declarações do código; extrai `text/title-and-terminal.csv` do `main.zpk` convertido; e usa `x1_text_import_adapter.py` + `txcodec.py` para importar somente strings realmente presentes na ISO e comprovadamente mapeadas. Linhas ocultas/locked não são importadas por padrão; avisos do codec e recusas inesperadas interrompem a criação de mod. Se passar, produz somente uma pasta de mod local e executa `zmod diff` e `zmod check`.

#### Próxima etapa

1. Com a CI #159 verde no commit `a7a8d25afcba6188a26d19287640053d5b285bcf`, pedir ao usuário uma única execução de `x1_ov02_local_audit.ps1`, usando a ISO somente como fonte local/read-only e o main/render pack convertidos que já estão em `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196`. O comando completo deve baixar o código pelo codeload em vez de depender de Git. O jogo pode permanecer aberto: o runner usa o perfil dedicado `zmod-profile`, não o `runtime-profile`.

3. Receber somente as linhas-resumo `OV02_*`, `OV02_ADAPTER_*`, `OV02_CHANGED_MOD_FILES` e `OV02_LOCAL_MOD_CHECK`. Não pedir rows.json, CSV, relatórios, ISO, packs, assets ou textos extraídos.
4. Se a importação local não produzir diferenças, registrar quais textos do ISO já coincidem com o alvo ou quais owners continuam sem mapeamento, sem inventar traduções. Se produzir mod local validado, inspecionar o diff/relatório de chaves e então preparar uma rodada de runtime isolada.
5. Não instalar o mod nem criar ZPK. Uma eventual revisão visual exige fechar/reiniciar somente a instância isolada com a pasta do mod, em momento posterior; nenhum ZPK final deve ser criado/instalado sem aprovação explícita do usuário.
6. Preservar todos os e-mails, descrições Tech, páginas UML e imagens que o usuário já confirmou em PT-BR; nenhuma tradução manual deve ser adicionada às lacunas da ISO.

A auditoria visual binária limpa já registrada acima não substitui esta etapa de importação textual. Nenhum arquivo da ISO, pack ativo ou perfil %APPDATA%\zohar foi alterado.

### 26/12/2026 — revalidação do estado do fork e upstream antes da auditoria OV02

Antes de continuar a etapa OV02, foi feita uma nova leitura dos refs e das execuções diretamente no GitHub, sem editar código:

- `work/ptbr-compat` está no commit documental `833ac412763713b4c65876b87aec3d2913ecf8ea`, filho do último commit de código `a7a8d25afcba6188a26d19287640053d5b285bcf`. A alteração de `833ac41` é apenas o registro do runner isolado.
- A comparação atual de `main...work/ptbr-compat` confirma 401 commits à frente e 0 atrás; a base comum e o HEAD de `main` continuam em `edad942ec37448c0740d9e282a8aaea24f88583e`. Nenhuma alteração foi feita em `main`, na base da branch ou no repositório original.
- A release mais recente do upstream `OpokXeno/project-zohar` continua sendo `0.4.3` (publicada em 25/12/2026); o HEAD atual de upstream é `86cafef3273c5b1a5d5893cb112c345bb9491df3`. A comparação desde a base da release anterior `b9614546a4ea3404fe13d57d6652da23225e16a6` confirma 12 commits à frente e 0 atrás. As mudanças X1/compartilhadas relevantes já foram portadas seletivamente nos commits documentados acima; as correções exclusivas de Episode II/III não foram importadas.
- A CI #159 (run `51984053837`) permanece concluída com `success` para o commit de código `a7a8d25`. Foram confirmados os passos de bridge/adaptor, auditorias X1, verificações PowerShell 5.1, Configure, Build Windows, conversores sintéticos e archive/artifact; o job separado de Release ficou `skipped`. O commit `833ac41` é só documentação e o workflow ignora `PROJECT_HANDOFF.md`, `PROJECT_CONTEXT.md` e `docs/**` em pushes.
- Foram relidos o runner `x1_ov02_local_audit.ps1`, o bridge, o importador e os consumers de OV02. O mapeamento permanece fail-closed: owner/registro/inicializador devem concordar; texto precisa mapear a uma chave presente; conflitos, avisos de codec e recusas inesperadas bloqueiam a criação do mod. Buffers alterados por bytes pelo runtime permanecem excluídos.
- Nenhuma execução local foi feita nesta revisão, pois a ISO, os packs convertidos e o perfil pertencem ao computador do usuário. Nenhuma ISO, pack, perfil, texto ou asset foi lido/alterado por esta sessão; nenhum ZPK foi criado/instalado.

**Próxima ação inalterada:** executar uma vez o runner OV02 em PowerShell 5.1 com a ISO em somente leitura e o `main.zpk`/ `render.zpk` já convertidos em `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196`. Compartilhar somente as linhas agregadas `OV02_*`, `OV02_ADAPTER_*`, `OV02_CHANGED_MOD_FILES` e `OV02_LOCAL_MOD_CHECK`; nunca os relatórios/CSV/JSON ou os textos extraídos. Não criar pack nem instalar mod nesta etapa.

### 26/12/2026 — inventário de caminhos locais, correção do BuildRoot pendente e regra PowerShell

Este registro consolida os caminhos operacionais conhecidos para evitar que o usuário tenha de redescobrir pastas já utilizadas. Caminhos marcados como **confirmados/documentados** vieram de execuções anteriores registradas no handoff; ainda devem ser validados automaticamente com `Test-Path` no início de uma nova execução, sem perguntar ao usuário enquanto continuarem válidos. Caminhos **não confirmados** não podem ser tratados como fatos.

#### Caminhos locais conhecidos para Episode I / OV02

| Uso | Caminho | Estado / observação |
|---|---|---|
| Checkout local do fork | `C:\Users\Yago\project-zohar-ptbr` | Confirmado em registros anteriores; usar somente a branch `work/ptbr-compat`. |
| ISO local de Xenosaga Episode I (USA) | `C:\Users\Yago\Desktop\Demais pastas\xdelta\Xenosaga Episode I - Der Wille zur Macht (USA).iso` | Caminho já registrado e reutilizável. Somente leitura; nunca pedir upload nem copiar para o repositório. |
| Extractor / codec | `C:\Users\Yago\Xenosaga1PythonExtractor` | Caminho já registrado. Contém/utiliza `txfam_ovl.py`, `txcodec.py` e auxiliares. |
| Runtime root da validação visual CI #154 | `D:\Zohar-MediaAudit\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196` | Confirmado no histórico da preparação OV02 atual. |
| Main pack convertido | `D:\Zohar-MediaAudit\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\converted\main.zpk` | Esperado dentro do runtime root acima; validar existência antes de executar. |
| Render pack convertido | `D:\Zohar-MediaAudit\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\converted\render.zpk` | Deve ficar ao lado do `main.zpk`; validar existência antes de executar. |
| Perfil runtime preservado | `D:\Zohar-MediaAudit\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\runtime-profile` | Perfil de runtime já existente. O runner OV02 usa outro perfil isolado, `WorkRoot\zmod-profile`; não misturar nem substituir. |
| Runner da auditoria OV02 | `tools\translation\x1_ov02_local_audit.ps1` dentro do checkout local | Caminho relativo confirmado no fork. |
| ZMOD antigo 0.4.1 | `C:\Users\Yago\Desktop\Demais pastas\zohar-0.4.1-windows-x86_64\zohar-0.4.1-windows-x86_64\zmod.exe` | Caminho histórico confirmado, mas **não usar como substituto automático do pacote 0.4.3**. |
| Pacote Windows 0.4.3 | ZIP interno `zohar-0.4.3-windows-x86_64.zip`; raiz interna `zohar-0.4.3-windows-x86_64\` | Estrutura/arquivo validados no artefato CI #154; isso **não registra o diretório onde o usuário o extraiu**. SHA-256 do ZIP interno: `03c0ce8d045ab0508c50561ce4bf638a4da8088c0b872ed8543d9ef24ac8fe46`. |
| BuildRoot local do pacote 0.4.3 | `D:\Zohar-MediaAudit\zohar-0.4.3-ci154-test\zohar-0.4.3-windows-x86_64` | **Confirmado pelo usuário em 26/12/2026**: `zmod.exe` e `x1.project.zpk` foram encontrados lado a lado. |

#### Regras permanentes de documentação de caminhos

- Ao escolher, receber, descobrir ou criar um caminho local relevante, registrar neste documento o propósito, o caminho completo, se é confirmado ou apenas hipótese, a data/marco em que foi usado e se é temporário ou persistente.
- Registrar também caminhos derivados importantes: executáveis e respectivos diretórios-base, ISO, packs, perfil ativo e perfil isolado, extractor/codec, checkout, WorkRoot, logs, relatórios, candidatos e artefatos.
- Antes de solicitar ao usuário que procure ou informe um caminho, consultar primeiro este inventário e o histórico do projeto. Reutilizar os caminhos existentes e validar com `Test-Path`; só perguntar pelo novo caminho se o registro estiver comprovadamente inválido ou desatualizado.
- Nunca transformar um caminho presumido em caminho confirmado. Identificar explicitamente hipóteses, tentativas que falharam e locais ainda desconhecidos.
- Não registrar conteúdo sensível extraído do jogo, strings, dumps ou relatórios privados no GitHub. Registrar somente caminhos e metadados operacionais necessários.

#### Regra permanente para scripts e comandos PowerShell

- Todo script PowerShell não trivial ou operação potencialmente demorada deve exibir progresso visível com `Write-Progress`, etapas nomeadas e atualização contínua; não deixar o usuário sem indicação do que está acontecendo.
- Sempre que houver uma quantidade total mensurável (arquivos, bytes, itens ou etapas), mostrar percentual e uma barra de progresso baseada no trabalho realmente concluído.
- Calcular e exibir ETA/tempo restante quando houver taxa de progresso suficientemente estável. Se não houver total mensurável ou se a ferramenta nativa não expuser progresso, mostrar a fase atual e o tempo decorrido; não inventar percentual nem ETA.
- Para processos nativos longos (conversão, extração, build, compactação), capturar stdout/stderr em tempo real quando viável, atualizar progresso por fase ou por unidade real observável e preservar logs completos. Se a ferramenta não expuser progresso interno, explicar essa limitação no próprio console e não simular uma barra falsa.
- Todos os comandos enviados ao usuário devem ser completos, prontos para copiar/colar, indicar claramente que devem ser executados no Windows PowerShell 5.1 e incluir verificações de pré-condição, mensagens claras e tratamento de erro.
- Antes de rodar qualquer operação destrutiva ou que escreva em ISO, packs, perfis ou dados de jogo, manter o gate de segurança já definido neste projeto; uma barra de progresso não substitui validação nem autorização.

**Estado no momento deste registro:** a auditoria OV02 ainda não foi executada. A busca sem resultados em `C:\Users\Yago\Desktop\Zohar-MediaAudit` somente demonstrou que o BuildRoot do pacote 0.4.3 não está identificado nesse diretório com os dois arquivos esperados; não prova que o pacote inexista ou que não tenha sido extraído em outro local. Nenhum pack, ISO, perfil ou arquivo de jogo foi alterado por essa tentativa.



### 26/12/2026 — BuildRoot 0.4.3 localizado e alertas de conclusão PowerShell

O usuário concluiu a busca de diretórios e identificou a pasta correta do pacote Windows 0.4.3 usado na validação CI #154. A saída do PowerShell mostrou `zmod.exe` e `x1.project.zpk` lado a lado; portanto, o BuildRoot agora está **confirmado estruturalmente**:

- **BuildRoot ativo 0.4.3 (CI #154):** `D:\\Zohar-MediaAudit\\zohar-0.4.3-ci154-test\\zohar-0.4.3-windows-x86_64`
- Executável: `D:\\Zohar-MediaAudit\\zohar-0.4.3-ci154-test\\zohar-0.4.3-windows-x86_64\\zmod.exe`
- Project pack: `D:\\Zohar-MediaAudit\\zohar-0.4.3-ci154-test\\zohar-0.4.3-windows-x86_64\\x1.project.zpk`
- Base da pasta de teste do pacote: `D:\\Zohar-MediaAudit\\zohar-0.4.3-ci154-test`. Não confundir com o runtime root CI #154, que continua separado em `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196`.

A mesma busca encontrou diretórios históricos de 0.4.2 e 0.4.1. Eles ficam registrados apenas para evitar confusão; não são o BuildRoot selecionado para OV02:
- 0.4.2: `C:\\Users\\Yago\\Desktop\\Demais pastas\\xdelta\\zohar-0.4.2-windows-x86_64`
- 0.4.2: `C:\\Users\\Yago\\Desktop\\zohar-0.4.2-windows-x86_64`
- 0.4.2: `C:\\Users\\Yago\\Downloads\\Zohar-PTBR-CI122-Test\\zohar-0.4.2-windows-x86_64`
- 0.4.1 antigo: `C:\\Users\\Yago\\Desktop\\Demais pastas\\zohar-0.4.1-windows-x86_64\\zohar testes`
- 0.4.1 distribuição anteriormente registrada: `C:\\Users\\Yago\\Desktop\\Demais pastas\\zohar-0.4.1-windows-x86_64\\zohar-0.4.1-windows-x86_64`

A busca foi concluída pelo usuário em 26/12/2026. Esta confirmação deriva da saída que identificou os dois arquivos requeridos na mesma pasta; ainda se fará validação automática de pré-condições no início do runner. Nenhum desses arquivos foi executado ou modificado pela busca.

#### Notificações de término para comandos PowerShell

O usuário solicitou também sinalização de conclusão, além da barra de progresso:
- Ao concluir scripts e operações demoradas, emitir alerta sonoro.
- Exibir notificação nativa do Windows quando disponível, sem exigir módulos externos; priorizar Toast notification e usar notificação da área de notificação como fallback quando apropriado.
- Distinguir sucesso, falha e cancelamento com sinais diferentes quando possível.
- Considerar que o Windows pode suprimir notificações por Focus Assist/Não Perturbe; não prometer que um Toast será sempre visível. O alerta sonoro local deve ser mantido como fallback e falhas na notificação não podem mascarar o resultado principal.
- Manter barra de progresso e ETA somente quando houver dados reais; se o processo nativo não expuser progresso interno, mostrar fase e tempo decorrido, sem inventar porcentagem/ETA.

**Próxima etapa:** executar uma única vez `tools/translation/x1_ov02_local_audit.ps1` com o BuildRoot 0.4.3 acima, ISO e packs já registrados. WorkRoot deve ser um diretório novo e inexistente. Continuam valendo os limites: ISO em somente leitura; runtime-profile intacto; usar perfil isolado `WorkRoot\\zmod-profile`; sem criar ZPK, sem instalar mod e sem reiniciar o jogo. Compartilhar somente linhas agregadas `OV02_*`, `OV02_ADAPTER_*`, `OV02_CHANGED_MOD_FILES` e `OV02_LOCAL_MOD_CHECK`, nunca logs/JSON/CSV/textos extraídos.


### 26/12/2026 — monitoramento e alertas no runner OV02

Depois de o usuário confirmar o BuildRoot do pacote 0.4.3, o runner `tools/translation/x1_ov02_local_audit.ps1` foi atualizado na branch `work/ptbr-compat`:
- Commit `997576e592916f51a9d25f2d371694c6b67cd8d3`: progresso indeterminado durante cada processo nativo, com identificação da fase e relógio de tempo decorrido atualizado a cada segundo; ao concluir, informa a duração daquela etapa.
- Commit `b5463567524cc6fae068eba0e90cb5598e44957d`: alerta sonoro diferenciado para sucesso, falha e interrupção, usando sons do Windows e fallback de beep; notificação Windows Toast quando disponível, com fallback para aviso da área de notificação.
- O extractor `txfam_ovl.py` e o `zmod.exe` não expõem percentual interno nem eventos de avanço. Portanto, o runner não simula percentual ou ETA; durante esses processos mostra a fase ativa e o tempo decorrido. O tempo restante só será incluído em scripts quando houver uma métrica real para calculá-lo.
- As notificações nativas podem ser suprimidas pelo Não Perturbe/Assistente de Foco; o som é tentado independentemente. Falha na notificação não deve mascarar o resultado da auditoria.
- A proteção operacional permanece igual: ISO em somente leitura; `main.zpk` e `render.zpk` apenas como entradas; perfil runtime ativo preservado; operações do zmod no perfil isolado `WorkRoot\\zmod-profile`; o runner não cria ZPK, não instala mod e não reinicia o jogo.
- A CI #161 (run `52014071350`, commit `b5463567524cc6fae068eba0e90cb5598e44957d`) foi disparada por push e estava **em andamento** no momento deste registro. O passo dedicado de parser PowerShell 5.1 para o runner OV02 ainda precisava concluir. Não executar a auditoria local até confirmar esse resultado.
- A execução anterior #160 (run `52014028893`, commit intermediário `997576e592916f51a9d25f2d371694c6b67cd8d3`) foi cancelada pelo push seguinte; não conta como validação.
- Nenhum script foi executado no Windows do usuário nesta etapa; nenhuma ISO, pack, perfil ou dado do jogo foi alterado.

Próximo passo depois da CI #161: fornecer um comando completo que obtenha os três arquivos do runner por codeload, valide todos os caminhos conhecidos (incluindo o BuildRoot agora confirmado), use um WorkRoot novo, e rode a auditoria uma vez. O comando deve mostrar progresso real de download com percentual/ETA; durante processos nativos, fase + tempo decorrido; avisar ao final com som e notificação. Receber somente linhas agregadas OV02; nunca solicitar logs, CSV, JSON, ISO, packs ou textos extraídos.


### 26/12/2026 — primeiro bootstrap OV02, política de execução e progresso percentual

O usuário executou o bootstrap PowerShell 5.1 e confirmou automaticamente as pré-condições:
- Python 3.12.10 (64-bit).
- ISO, extractor/codec, BuildRoot 0.4.3, main.zpk, render.zpk e runtime profile foram encontrados nos caminhos já documentados.
- BuildRoot ativo confirmado: D:\Zohar-MediaAudit\zohar-0.4.3-ci154-test\zohar-0.4.3-windows-x86_64.
- A extração do ZIP codeload terminou com 14,2 MB em 75,9368 s, aproximadamente 0,187 MB/s de média observada. A resposta HTTP não informou Content-Length; por isso, a primeira versão do bootstrap não tinha total de bytes e caiu no ramo de tempo decorrido, sem PercentComplete. Essa taxa é da conexão observada com codeload, não mede isoladamente a velocidade contratada do ISP.
- Os três scripts foram extraídos e os hashes Git-blob foram validados.
- Pasta local de scripts criada e deixada no disco pelo bootstrap (o cleanup foi saltado por erro de lógica no invocador): D:\Zohar-MediaAudit\_ov02-runner-20261226-185826-17f37409. Pode ser reutilizada se ainda existir; não baixar novamente o ZIP inteiro sem necessidade.
- WorkRoot pretendido: D:\Zohar-MediaAudit\x1-ov02-local-audit-20261226-185826-17f37409. O runner não chegou a carregar; portanto, esse WorkRoot não foi criado pela auditoria.
- A execução falhou ao tentar carregar o runner .ps1 por causa da ExecutionPolicy. O invocador marcava $RunnerStarted = $true antes de confirmar o início do script e, por isso, pulou seu alerta externo de falha. O finally interno do runner também não executou. Esta é a razão de não ter sido ouvido o som nessa falha.
- Resultado: a auditoria OV02 não começou. ISO, packs e runtime profile não foram escritos ou modificados. Apenas os três scripts foram baixados/extraídos para a pasta local citada; o ZIP temporário foi removido.

#### Correção do progresso do runner

- O commit 51f821113feb3fdbad930f6dd0ddaf262e601037 atualiza tools/translation/x1_ov02_local_audit.ps1 para mostrar percentual real por fases concluídas. O máximo de sete processos nativos corresponde a sete marcos; o percentual avança somente quando cada processo termina. O estado atual da fase aparece na barra durante a execução.
- As ferramentas txfam_ovl.py e zmod.exe não fornecem progresso interno por bytes/itens nem ETA. Não interpolar nem inventar uma porcentagem contínua ou tempo restante. A barra indica explicitamente que o percentual é por etapas concluídas; se um processo demorar, o valor permanece no último marco até ele terminar.
- Em retornos antecipados corretos (por exemplo, nenhuma linha mapeável ou nenhuma tradução elegível), o runner fecha em 100% e informa que fases condicionais posteriores não eram necessárias.
- A CI #162 (run 52014376845) passou integralmente no runner anterior com alerta sonoro/notificação e parser PowerShell 5.1, mas não validou a nova barra percentual. A CI #164 (run 52015349445) falhou apenas no contrato textual do teste estático: o runner dizia 'concluído por etapas' enquanto o teste exigia literalmente 'progresso por etapas'. A redação do status foi alinhada no commit 720763ed56062f180b02f0c5153694908a69f835. A CI #165 foi cancelada pela atualização imediata do workflow; a nova execução #166 (commit c83f82c7b3ae888dce6448e9a0cb4752bf36b2b3) foi enfileirada e ainda aguarda validação.
- Próximo passo: aguardar CI #164. Se passar, atualizar somente o arquivo x1_ov02_local_audit.ps1 dentro da pasta local já baixada (não baixar codeload inteiro), então executar com uma política de execução temporária restrita ao processo atual, restaurando-a ao terminar. O invocador deve alertar também quando o runner nem sequer consegue iniciar. Usar um novo WorkRoot após checar que o caminho pretendido ainda não existe.

#### Regra PowerShell refinada

- A barra de progresso deve exibir percentual sempre que houver marcos reais mensuráveis; para ferramentas sem telemetria interna, usar percentual de fases concluídas, avançando apenas no encerramento de cada fase. Nunca simular progresso suave.
- Mostrar a fase em andamento dentro da barra. ETA só quando a métrica/taxa for confiável; não estimar o fim de fases diferentes com base em médias incomparáveis.
- Todo script demorado deve emitir som no sucesso, falha ou cancelamento e tentar notificação do Windows, independentemente de o processo principal ter iniciado corretamente. Falha do mecanismo de notificação nunca deve mascarar o erro principal.
- Se a política de execução precisar de ajuste, usar somente escopo Process, temporário, e restaurar a configuração anterior. Nunca alterar CurrentUser/LocalMachine nem orientar desativação permanente de ExecutionPolicy.

### 26/12/2026 — diagnóstico da falha OV02 bridge e correção de raiz de repositório

O usuário executou o runner com progresso percentual validado e alertas; o processo PowerShell filho iniciou corretamente, e as fases iniciais passaram:
- Python 3.12.10 (64-bit) confirmado.
- Extração read-only da ISO concluída e JSON de linhas foi produzido.
- O bridge terminou com exit code 2 antes de criar o relatório de mapeamento; o runner registrou o erro em WorkRoot local.
- WorkRoot da execução: D:\Zohar-MediaAudit\x1-ov02-local-audit-20261226-192226-65f4c740.
- Pasta local dos três scripts: D:\Zohar-MediaAudit\_ov02-runner-20261226-185826-17f37409.
- O usuário compartilhou apenas o resumo do erro, sem enviar JSON/CSV/relatórios ou o arquivo de log. ISO e packs permanecem intocados.

#### Causa estrutural identificada no código

x1_ovl_table_bridge.py define ROOT = Path(__file__).resolve().parents[2] e, por padrão, resolve games/x1/src/ov02/* e games/x1/text/ov02.en.txt relativos à raiz do repositório. No bootstrap anterior, o bridge foi extraído diretamente na pasta temporária _ov02-runner-*, sem preservar a hierarquia tools/translation. Ao executar dali, ROOT aponta para a unidade ancestral, não para o checkout C:\Users\Yago\project-zohar-ptbr. Assim, a resolução das fontes/tabela padrão aponta para caminhos inexistentes. A função main captura OSError, UnicodeError, JSONDecodeError e ValueError, imprime error: ... em stderr e retorna código 2. O código 2, sozinho, é genérico; a discrepância de raiz é a causa estrutural prevista pela organização atual do bootstrap.

#### Correção aplicada

- Commit b799f95b056939ac6695a4a0f91a238d13412f5a modifica tools/translation/x1_ov02_local_audit.ps1 para exigir RepositoryRoot, validar a presença da tabela OV02 e dos sete fontes C, e passar os caminhos absolutos por --ov02-text-table e sete ocorrências de --source-ov02-c. O bridge deixa de depender do cálculo automático de raiz da pasta temporária.
- O teste estático da CI exige agora RepositoryRoot, --ov02-text-table e --source-ov02-c.
- O checkout local registrado continua sendo C:\Users\Yago\project-zohar-ptbr, branch work/ptbr-compat. Antes de reutilizar essas fontes locais, o próximo bootstrap deve validar o SHA-1 Git blob de cada arquivo contra as versões revisadas no fork:
  - games/x1/text/ov02.en.txt: b67dd83815c9eadd5815d5f2aa598a20acc0a8d7
  - games/x1/src/ov02/task_umn_top_win.c: d0aa0c84a58b0ae96d49224456b51c080cec1520
  - games/x1/src/ov02/title_hdd_install.c: bd870cd38deb1dbce197ca420b15d588469cdeaf
  - games/x1/src/ov02/tsk_umn_mail_pas.c: 4899b35f0e117b53cd3ff9f75847165f7820e4a9
  - games/x1/src/ov02/tsk_umn_plugin_pas.c: eef28eb37f8caa92a982b525cd7f10eb75cbcf86
  - games/x1/src/ov02/tsk_umn_simulation_pas.c: b0089485988417ce9124fb96018c9897e40c35ec
  - games/x1/src/ov02/tya_uml.c: 657331cfaf3e25513ad4aada63b83fa88041f49b
  - games/x1/src/ov02/umn_guno_data_base_get.c: 3026d66c7392fd58370c678dfac8e1711f419dea
- A execução anterior #166 (52015491561, commit c83f82c7b3ae888dce6448e9a0cb4752bf36b2b3) concluiu com sucesso: sintaxe PowerShell 5.1 dedicada, Configure, Build, testes sintéticos e arquivo de distribuição aprovados; job release separado skipped. Isso não validou os dados ISO locais.
- A CI #167 (52017716847) para o commit b799f95... foi enfileirada para validar os parâmetros de caminho explícitos. Não executar o runner atualizado até conferir o resultado da checagem PowerShell 5.1.
- Próxima execução deve atualizar apenas x1_ov02_local_audit.ps1 na pasta temporária existente, validar hash, exigir os oito arquivos do checkout local com hashes acima, passar -RepositoryRoot C:\Users\Yago\project-zohar-ptbr e usar um WorkRoot novo. Não enviar logs/JSON/CSV/textos extraídos. Em caso de outro erro do bridge, compartilhar apenas a linha error: sanitizada (sem conteúdo de rows) ou um status agregado seguro.

### 26/12/2026 — rastreamento da divergência de tya_uml.c e origem de build

A validação estrita do bootstrap interrompeu a auditoria porque o arquivo local `games/x1/src/ov02/tya_uml.c` tem o Git blob SHA `5780cac3605f723d6c1f538343e3faed19b08f3f`, diferente do SHA `657331cfaf3e25513ad4aada63b83fa88041f49b` esperado pela branch e pelo build. A comparação local/remota confirmou diferença estrutural real; não é BOM nem quebra de linha.

#### Proveniência confirmada

- O hash local `5780cac3605f723d6c1f538343e3faed19b08f3f` corresponde exatamente a `tya_uml.c` no commit `fa8b0e80e60ce9ab0ac8497da832947f0e4d2f58` (20/12/2026).
- O BuildRoot usado no teste local foi produzido a partir da CI #154, run `51914880003`, cujo commit é `ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`. Nesse commit, `tya_uml.c` tem o hash esperado `657331cfaf3e25513ad4aada63b83fa88041f49b`.
- Os outros sete arquivos do conjunto OV02, inclusive `ov02.en.txt`, têm os mesmos hashes na CI #154 e na validação do checkout local. A divergência isolada é `tya_uml.c`.
- A branch `work/ptbr-compat` introduziu depois o resolvedor de imagens UML no commit `efb7ca8a4db0486f510ddfe63a08f54f694d864c` (24/12/2026), seguido de correções `c113a352196af2cd7b5dc3441cd2345d59168e57` e `d0347800276a02dfb39442d192305fd7df827ee8`. Portanto, o arquivo local é uma versão histórica válida, mas não corresponde ao código-fonte do BuildRoot CI #154.

#### Compatibilidade com o bridge OV02 textual

As duas versões foram comparadas quanto aos dados que `x1_ovl_table_bridge.py` extrai de `tya_uml.c`:
- Inicializadores e registros de ponteiros são idênticos: `idx_7 -> uml_index_letters` e `idx_kana -> tya_uml_idx_kana`.
- O parser de chamadas diretas de texto não produz tabelas para esse arquivo em nenhuma das versões.
- O parser de arrays estáticos de texto também não produz tabelas em nenhuma das versões.

Assim, para o escopo específico da auditoria de mapeamento de texto OV02, ambas as versões fornecem as mesmas entradas relevantes. Ainda assim, a auditoria deve usar como referência o código correspondente ao BuildRoot testado, para manter rastreabilidade.

#### Correção operacional definida

- Não sobrescrever nem editar o checkout local `C:\Users\Yago\project-zohar-ptbr`.
- Criar um staging root temporário contendo os oito arquivos OV02 exigidos pelo runner. Copiar do checkout os sete arquivos já validados e obter apenas `tya_uml.c` da referência exata da CI #154 (`ddaed1f8e8764f416b07f52ca8ae83342e04ec3c`), validando o Git blob SHA `657331cfaf3e25513ad4aada63b83fa88041f49b` antes de gravar.
- Passar o staging root como `-RepositoryRoot` ao runner. O bridge recebe os caminhos absolutos para os oito arquivos e a tabela OV02; nenhum arquivo do checkout original, ISO, pack ou runtime é modificado.
- O staging deve ser registrado com seu caminho e hashes finais após ser criado.
- CI #167 (run `52017716847`, commit `b799f95b056939ac6695a4a0f91a238d13412f5a`) terminou com sucesso integral no job Windows; o job de release ficou `skipped`. Isso valida a CI do runner/bridge, mas não substitui a execução local contra a ISO.
- Próximo passo: executar o bootstrap revisado com criação e validação do staging root; depois, se todas as precondições forem aprovadas, rodar uma única auditoria usando esse root isolado.


### 26/12/2026 — bootstrap OV02 com staging alinhado ao BuildRoot CI #154

- O arquivo local \`tools/translation/x1_ov02_local_bootstrap.ps1\` foi adicionado no commit \`066ec8d36ce39c43f3d2e4acf934ebfb5e72ea33\` e atualizado pelos commits \`cbe7d3c4faad63b5bcd2a8de39639fcf28f7bafc\` e \`b067933e65a87dd5b406621ec197d3f8ec0ee1cf\`.
- Git blob do conteúdo final do bootstrap: \`313176bd0a497e984b2440ff8ba259c5802078fa\`.
- O bootstrap usa somente Windows PowerShell 5.1/.NET para calcular Git blob SHA-1; não depende de Git instalado. Os autotestes incluem hashes conhecidos de blob vazio e do conteúdo \`abc\`.
- O bootstrap reconhece \`tya_uml.c\` local apenas se corresponder à versão da CI #154 (\`657331cfaf3e25513ad4aada63b83fa88041f49b\`) ou à versão histórica comprovada do commit \`fa8b0e80e60ce9ab0ac8497da832947f0e4d2f58\` (\`5780cac3605f723d6c1f538343e3faed19b08f3f\`). Em ambos os casos, o checkout original é preservado.
- No caso histórico observado, copia os sete fontes/tabela locais já validados e obtém apenas \`tya_uml.c\` do commit exato da CI #154 (\`ddaed1f8e8764f416b07f52ca8ae83342e04ec3c\`) para um staging root temporário sob \`D:\Zohar-MediaAudit\`. Todos os oito arquivos do staging são verificados novamente antes de executar o runner.
- O runner recebe \`-RepositoryRoot\` apontando para esse staging isolado. A ISO, BuildRoot, packs, runtime profile e checkout não são escritos pelo bootstrap.
- O bootstrap usa diretórios únicos por execução: \`_ov02-ci154-source-staging-<timestamp-guid>\` e \`x1-ov02-local-audit-ci154-<timestamp-guid>\`. O caminho real deve ser registrado depois que a execução local o imprimir.
- A CI #172 (run \`52020932748\`, commit \`b067933e65a87dd5b406621ec197d3f8ec0ee1cf\`) executou com sucesso o passo Windows **Check the PowerShell 5.1 OV02 bootstrap**, incluindo ParseFile e \`-SelfTest\`. Na última consulta, o job Windows ainda estava em \`Configure\`; build/testes sintéticos posteriores não foram confirmados.
- Próximo passo operacional: baixar o bootstrap do commit \`b067933e65a87dd5b406621ec197d3f8ec0ee1cf\`, validar o blob \`313176bd0a497e984b2440ff8ba259c5802078fa\`, executar primeiro \`-SelfTest\` e só então executar o bootstrap completo. Compartilhar apenas caminhos do staging/WorkRoot, resultados de hashes e indicadores agregados \`OV02_*\` / \`OV02_ADAPTER_*\` / \`OV02_CHANGED_MOD_FILES\` / \`OV02_LOCAL_MOD_CHECK\`; nunca compartilhar rows JSON, CSV, logs ou textos extraídos.


#### 26/12/2026 — correção do endereço de download do bootstrap

- O comando local de download falhou com HTTP 404 porque a URL publicada no launcher misturou parte do SHA do blob do arquivo com o SHA do commit. O usuário não causou a falha; nenhum bootstrap foi gravado por essa chamada HTTP.
- URL correta, conferida pelo caminho de arquivo do GitHub no commit \`b067933e65a87dd5b406621ec197d3f8ec0ee1cf\`:
  \`https://raw.githubusercontent.com/mYagoSec/project-zohar-ptbr/b067933e65a87dd5b406621ec197d3f8ec0ee1cf/tools/translation/x1_ov02_local_bootstrap.ps1\`
- O blob do arquivo nesse commit foi reconfirmado como \`313176bd0a497e984b2440ff8ba259c5802078fa\`, 19.273 caracteres. A resposta do GitHub contém o autoteste esperado. O launcher deve usar o commit SHA completo (40 caracteres), não o hash do blob do arquivo.
- CI #172 (run \`52020932748\`) passou pelo passo **Check the PowerShell 5.1 OV02 bootstrap**, incluindo o autoteste. Na última consulta, o job Windows estava em \`Build\`; ainda sem conclusão global.
- Próximo passo: repetir somente a transferência do bootstrap com a URL acima, verificar o blob exato e executar \`-SelfTest\` antes da auditoria. Se o download retornar outro erro, não tentar URL alternativa por inferência; registrar a resposta e interromper.


### 26/12/2026 — causa exata da divergência do runner local (bootstrap interrompido antes da ISO)

- O último bootstrap falhou ao validar `x1_ov02_local_audit.ps1` na pasta local já existente `D:\Zohar-MediaAudit\_ov02-runner-20261226-185826-17f37409`.
- Hash observado pelo usuário: `1d9bb5b40c5d55c18d15cfd0c0d5e34ed1bd7e5e`. A consulta direta ao GitHub confirmou que este é exatamente o blob do runner no commit `720763ed56062f180b02f0c5153694908a69f835`.
- Hash exigido no bootstrap: `fc0adbcbfe82feb953b25b560f9c3b669c745cc5`, que é o blob do runner no commit `b799f95b056939ac6695a4a0f91a238d13412f5a`.
- Causa: a pasta temporária foi criada antes da atualização do runner para `b799f95`. O bootstrap de staging exigia o runner atualizado, mas não baixava/substituía explicitamente o runner antigo; apenas validava o arquivo que já estava na pasta. Portanto, a validação recusou corretamente um componente obsoleto, porém a preparação deveria ter garantido uma versão coerente de todos os scripts.
- Resultado desta tentativa: o bootstrap executou seu autoteste de hash Git com sucesso (a linha `OV02_BOOTSTRAP_SELF_TEST: PASS` apareceu duas vezes porque o filho imprimiu o sucesso e o launcher repetiu a confirmação); depois parou no hash do runner. `txfam_ovl.py dump` NÃO foi iniciado, a ISO não foi lida nesta tentativa, não houve zmod extract/diff/check e nenhum mod foi criado.
- Sons/notificações não causaram a divergência. A falha ocorreu na fase de validação dos arquivos, antes do `try/finally` do runner local; as notificações não participam de hashes, downloads ou seleção de fontes.
- Correção de processo obrigatória antes de pedir nova execução: eliminar pressupostos sobre o conteúdo de pastas temporárias antigas. Preparar um bundle fechado e versionado com bootstrap, runner, bridge e adapter todos pinados à mesma referência de código; o bootstrap deve baixar para arquivos com nomes/versionamento próprios, validar os quatro hashes, verificar compatibilidade dos argumentos e só então iniciar. Preferir uma pasta nova por versão em vez de reutilizar `_ov02-runner-*` antigo. O teste CI deve cobrir esse caminho de atualização/ausência de scripts, não somente sintaxe e autoteste isolado.
- Não solicitar que o usuário execute novamente o bootstrap atual. A próxima ação é corrigir o empacotamento e revisar o fluxo inteiro localmente/na CI antes de entregar um único comando.

### 26/12/2026 — primeiro teste real do mod de texto em jogo (smoke test visual)

O usuário executou o jogo pelo comando de validação anterior, que inicia zohar.exe com o mod candidato montado por --mod. O usuário confirmou que o jogo abriu e que o mod alterou substancialmente a interface. Esta é a primeira confirmação visual em runtime do mod; substitui a avaliação anterior que dizia que os testes de jogo ainda não tinham carregado o mod.

#### Áreas confirmadas como traduzidas ou com tradução visível

- Menu principal e navegação: aparecem em português as entradas de itens, ether, Attack Stock, Skills, personagem/equipe, A.G.W.S., forma de batalha e U.M.N.
- Combate: nomes/descrições de ataques usados em combate aparecem traduzidos.
- U.M.N.: as descrições de Plugin Module e E-mail aparecem em português; descrição de E-mail informa ler/responder e baixar anexos. O conteúdo de e-mails já estava em português no teste anterior.
- Skills: comandos como Extrair, Alocar e Cancelar aparecem em português.
- Attack Stock: comandos e explicações de alocação/uso aparecem em português (há um trecho abreviado semelhante a PTS.T, sem confirmação do significado).
- Ether: aparecem comandos em português para cancelar/alocar/usar pontos Ether, embora parte dos rótulos esteja abreviada.
- Menu: rótulos e descrições de várias categorias de navegação estão em português, inclusive textos relacionados a itens, Ether, Attack Stock, Skills, personagens/equipamentos, A.G.W.S., formação de batalha e U.M.N.

#### Lacunas e conteúdo misto observado

- U.M.N.: Plugin Module permanece como rótulo em inglês, embora sua descrição esteja traduzida. A área de E-mail ainda exibe New e No attachments. Dentro de uma mensagem, o comando de leitura aparece traduzido, mas History, Download e Cancel continuam em inglês. A barra superior mostra Mail/Folder. Tooltips continuam em inglês, por exemplo View selected mail, View history of selected mail, Download attachment e Cancel.
- Game Options: o usuário relata que todos os nomes das opções e respectivas descrições continuam em inglês.
- Forma de batalha: a tela ainda mostra Menu, Formation, Replace e Cancel.
- Personagem/equipe: algumas descrições de equipamentos e elementos da interface ainda estão em inglês; os atributos aparecem em parte como siglas (HP, EP, DEF) e em parte com nomes traduzidos.
- Tela de pausa/visualização de cutscene: o usuário relata que ainda não aparece traduzida.
- O HUD/estado de personagem contém Next Level ou abreviação semelhante, ainda sem classificação.
- Nomes como FG Shot, Single Line Purse, Triple Gatling Gun, R Blade e R Cannon foram vistos em áreas de personagem/combate. Não traduzir automaticamente: ainda é necessário determinar se são nomes próprios de habilidades/armas/ataques que a localização preserva, ou texto descritivo que deveria estar traduzido.

#### Interpretação técnica

- O mod está efetivamente montado em runtime e tem impacto visível. Portanto, as substituições de texto já integradas não são apenas válidas estruturalmente: uma parte relevante delas está sendo exibida pelo jogo.
- A presença simultânea de textos traduzidos e rótulos ingleses na mesma tela indica cobertura parcial das tabelas/caminhos de interface, não falha global do mod.
- Este smoke test foi qualitativo e depende do que o usuário conseguiu visitar; não representa uma auditoria completa de todas as telas, estados, tooltips ou cutscenes.
- Não houve aprovação para criar/instalar novo ZPK ou substituir o mod de validação. O teste foi apenas de execução do candidato existente.
- A CI #183 (run 52034783888, commit e8a1bd384843e637ba13b811cd19facef56a5e94) terminou com sucesso integral no workflow. Isso valida o estado do código até esse commit, mas não substitui validação local dos recursos/ISOs.

#### Próxima direção

1. Preservar a divisão entre conteúdo traduzido pela própria ISO convertida e os textos compilados em tabelas do executável/projeto Zohar.
2. Usar esta lista de telas/strings como uma matriz inicial para cruzar com as tabelas extraídas do Zohar e com as diferenças entre a ISO original e a traduzida.
3. Investigar primeiro as lacunas evidentes como Game Options, tooltips do U.M.N., rótulos de e-mail e comandos da formação de batalha.
4. Classificar nomes de golpes/armas e abreviações antes de qualquer alteração; não inventar traduções e não modificar conteúdo que a ISO traduzida deixou intencionalmente em inglês.
5. Continuar sem incluir ISO, dados do jogo, textos extraídos, CSVs, JSONs de auditoria ou relatórios locais no GitHub.

### 26/12/2026 — correlação inicial das lacunas visuais com chaves do texto-fonte

A leitura do relato de jogo contra os arquivos de texto do fork identificou correspondências exatas para várias lacunas. Isto ainda não prova que a ISO PT-BR tenha traduzido cada chave; prova que cada elemento possui uma entrada identificável no projeto e pode ser auditado individualmente.

#### U.M.N. / e-mail — games/x1/text/ov02.en.txt

- Plugin Module é a chave top_menu_plugin_title (texto-fonte: Plug-in Module), distinta de top_menu_plugin_help (descrição dos plug-ins). O usuário viu a descrição em PT-BR e o título em inglês: caso de título/descrição independentes.
- Mail é top_menu_mail_title; a descrição traduzida é top_menu_mail_help. São entradas separadas.
- Barra/caminho de e-mail: mail_path_root_text (Mail), mail_path_folder_text (/Folder), mail_path_history_text (/History).
- Estado da lista: mail_new_prefix_text (New/), mail_no_attachments_text (No attachments.), mail_old_prefix_text (Old/).
- Tooltips vistos pelo usuário têm entradas próprias: mail_view_mail_help_text, mail_view_history_help_text, mail_download_attachment_help_text e mail_cancel_help_text.
- Comandos de menu também são individuais: mail_read_label (Read), mail_history_label (History), mail_download_label (Download), mail_cancel_label (Cancel), mail_menu_tag_text (Menu) e mail_select_tag_text (Select).
- A descrição principal do e-mail é top_menu_mail_help. A mistura vista pelo usuário pode, portanto, ser auditada por chave, sem tratar toda a tela como um único texto.

#### Game Options e formação — games/x1/text/main.en.txt

- O rótulo Game Options está em top_menu_game_options_text; a descrição do menu está em top_menu_game_options_description_text.
- O conjunto de nomes e descrições das opções aparece no grande campo menu_system_option_help_text, que contém vários blocos de configuração/defaults em uma única entrada. Verificar essa chave como bloco integral, preservando controles e preenchimentos.
- Formação usa battle_formation_label, formation_command_label, replace_command_label e formation_replace_cancel_text. As descrições também têm chaves próprias: menu_para_pt_rate_get_change_the_battle_formation_of, menu_para_pt_rate_get_replace_the_combatant_with_reserves e menu_para_pt_rate_get_cancel.
- Há ainda descrições de personagem/equipamentos em chaves separadas do mesmo grupo menu_para_pt_rate_get_*, coerentes com o usuário ter observado nomes/valores localizados e algumas descrições ainda em inglês.

#### Nomes de armas/ataques — games/x1/text/ov01.en.txt

- O arquivo possui eth_name_fgshot_text e eth_name_single_line_pierce_triple_gatling_gun_text. A segunda chave corresponde ao nome em inglês Single/Line/Pierce + Triple gatling gun; o relato oral pode ter soado como Single Line Purse.
- Esses valores são entradas do vocabulário de Ether/equipamento/combate, não rótulos genéricos de menu. Não inferir que devem ser traduzidos: comparar a entrada correspondente na ISO PT-BR e preservar o tratamento de nomes próprios usado pela própria localização.
- R Blade e R Cannon continuam sem classificação confirmada nesta leitura.

#### Próxima checagem técnica

Para cada chave acima, verificar no dump do executável da ISO traduzida se os bytes diferem do executável original, se as referências apontam sem ambiguidade e se a linha foi importada na tabela CSV do mod. A sequência distingue quatro situações: a ISO já traz o texto em inglês (sem trabalho permitido de tradução); a ISO traz PT-BR mas a linha não foi mapeada; a linha foi mapeada mas não está presente no CSV ativo; ou a linha está no mod mas o jogo usa outra origem/estado de interface. Nenhuma tradução nova deve ser inventada.

Os arquivos main.en.txt, ov02.en.txt e ov01.en.txt consultados nesta etapa são tabelas-fonte do fork em inglês. Eles servem para identificar chaves, não para afirmar quais conteúdos estão traduzidos na ISO do usuário.


### 26/12/2026 — correlação do log de batalha, erros de áudio e clipe MVS

O usuário forneceu um trecho de log de uma sessão real. O jogo iniciou a batalha, executou turnos de Shion, KOS-MOS e três inimigos, registrou `PL Win!`, `Battle End!` e concluiu um salvamento automático. Não houve evidência de encerramento inesperado nesse recorte.

#### Desempenho observado no log

- `frame.slow`: seis quadros excederam o orçamento de 33,4 ms em dez segundos; o pior trabalho medido foi 2.861,0 ms. O próprio detector registrou o estado `title screen`; não atribuir essa pausa à batalha sem outra evidência.
- `gpu.upload_waits`: houve alertas repetidos com throughput de escrita abaixo de 512 MiB/s, enquanto o teste inicial da memória de upload registrou 6.193 MiB/s. Pela lógica de `zdbg_detectors.cpp`, isso significa que a memória de upload foi rápida no teste inicial e as escritas posteriores esperaram pela GPU ou pelo processador ocupado por outro trabalho. Não prova defeito da RTX 2060 nem identifica sozinho qual processo estava ocupando o recurso.
- O salvamento automático terminou em `logic frame 180084`, com duração registrada de 1.635.075 µs. As linhas anteriores `automatic save due: it waits (...)` são etapas de espera/sincronização, não confirmação de falha.

#### `SetTrans err` — supressão esperada de transferência repetida

- A mensagem vem de `SND_SE_TRANS_SET_ERROR_FORMAT` em `games/x1/src/ov01/snd.c`.
- A função `x1_sndSeTrans` a emite quando `seId == SND_SE_ID_DAMAGE` e `sndDamageMark(bank)` já está marcado; nesse caso retorna 0 antes de enviar novamente os blocos SED/SWD.
- A rotina `x1_sndSePlay` marca o banco de dano na primeira reprodução e descarta as reproduções seguintes do mesmo banco até `sndInit2`.
- Portanto, as ocorrências mostradas são compatíveis com a proteção que limita o som de dano a uma reprodução por banco. Não tratá-las como falha de transferência, de tradução ou de integridade do arquivo.

#### `Ssd function error : -19` — índice de efeito fora do intervalo

- `-19` é `SSD_ERROR_EFFECT_INDEX` em `games/x1/include/ssd/ssd_err.h`.
- `SsdEffectData` declara `file_id` no offset `0x0e) e `effect_count` no offset `0x1a) em `games/x1/include/ssd/ssd_sec.h`.
- `x1_ssd_SsdPlayEffectParam` separa o identificador em `file_id = effect_id >> 16` e índice nos 16 bits inferiores; quando o índice é maior ou igual a `effect_count`, registra `SSD_ERROR_EFFECT_INDEX`.
- No log, os detalhes `0x21100002` até `0x2110000e` apontam para o identificador `0x2110` e índices de 2 a 14. Isso comprova solicitações de índices rejeitados pelo conjunto de efeitos carregado; ainda não comprova por que o conjunto e as solicitações divergem.
- Pouco antes, o jogo leu `data\\yamamoto\\snd\\sed\\mons007.bin` (126.976 bytes) e instanciou o inimigo de ID 117, `MONS007`. O mapa `enemyBaseSeName` do código associa precisamente o ID 117 à entrada `x1_sndMONS007Text` (índice 84). Há, portanto, uma correlação forte para investigar o container `mons007.bin`, mas o cabeçalho SED real ainda não foi lido nesta etapa; não declarar que `0x2110` pertence a esse container até verificar os bytes.
- A cobertura automatizada atual em `tests/test_x1_battle_sound.c` usa o personagem 2 e o inimigo 115 (`MONS005`); ela não exercita o inimigo 117 (`MONS007`). O wrapper `tools/sweep/x1_battle_sound_check.py` já existe para guardar as linhas de áudio de batalhas do sweep. Próxima checagem técnica: acrescentar/usar um diagnóstico direcionado para o container de `MONS007`, ler cada par SED/SWD e registrar `file_id`, `effect_count` e `bank_id`; então comparar o conjunto que contém `0x2110` com os índices solicitados. Não corrigir nem substituir áudio antes dessa leitura.

#### `mvs0042` — log de carregamento de clipe pequeno, não legenda

- A origem foi encontrada em `games/x1/src/main/unit6003.c`: `UNIT6003_LOADING_MVS_FORMAT` é documentado no próprio fonte como `mvs%04d を読み込みます` (japonês: “Loading mvs%04d”) e é impresso antes de `x1_RES_loadFile(..., UNIT6003_RES_TYPE_MVS, ...)`.
- O grupo de recursos MVS começa em 20.000; o identificador 0042 é carregado por uma unidade de monitor/tela do cenário (tipo de recurso MVS 10). A documentação `docs/x1/movies.md` distingue esses clipes pequenos IPUM dos filmes de cutscene completos `.pss`.
- A sequência japonesa exibida como caracteres ilegíveis no terminal pertence à mensagem de diagnóstico codificada em bytes antigos; não é texto renderizado na imagem do jogo, não é uma legenda e não indica corrupção do vídeo. Não criar uma tradução para essa linha de log.

#### Classificação e próximo passo

- Confirmado: o jogo concluiu a batalha e salvou; `SetTrans err` é a supressão de som de dano duplicado; `-19` é índice de efeito inválido; `mvs0042` é um log de carregamento de clipe MVS.
- Pendente: ler o cabeçalho dos bancos de `mons007.bin` para verificar se um SED tem `file_id=0x2110` e qual é seu `effect_count`; correlacionar esse limite aos índices 2–14 efetivamente solicitados. Não pedir outra batalha ao usuário nem alterar recursos do disco antes dessa análise.
- Manter a investigação de desempenho separada da integração PT-BR: o alerta de quadro lento aconteceu no estado `title screen`, e os avisos de upload descrevem contenção/espera, não uma falha de texto.
- Nenhuma ISO, pack, conteúdo de jogo, texto extraído ou relatório local foi adicionado ao repositório nesta etapa.


### 26/12/2026 — diagnóstico dos índices SED do MONS007 preparado como teste executável

- O código de `tests/test_x1_battle_sound.c` foi ampliado para inspecionar, sem tocar nos dados, os pares SED/SWD de `mons005.bin` (controle já usado pelo teste) e `mons007.bin` (inimigo ID 117 observado no log).
- Para cada banco, a rotina `inspect_container_effects` lê do SED `file_id` (offset `0x0e`), `effect_count` (`0x1a`) e `bank_id` (`0x1c`), e do SWD o `bank_id` (`0x12`). Registra os limites e destaca se o SED com `file_id=0x2110` existe e se o índice 14 é válido. Os offsets e tamanhos dos cabeçalhos/blocos são verificados antes da leitura.
- O teste agora aceita um argumento opcional `[path-to-main.zpk]`. Sem argumento, mantém `X1_TEST_MAIN_PACK`; com argumento, monta diretamente o pack indicado. Não modifica o pack.
- Foi encontrado que o arquivo de teste existia, mas estava órfão: não havia registro para `test_x1_battle_sound.c` em `tests/CMakeLists.txt`. O alvo foi agora registrado, com as bibliotecas de Episode I necessárias, includes internos e `SKIP_RETURN_CODE 77` quando o pack padrão está ausente.
- Commits desta etapa na branch `work/ptbr-compat`: diagnóstico no teste `3ac9f1a85d64476d55bd7cf6e7ed047ff38a188f`; registro CMake `9b9b17594f5d09ea3cb2943b6e9b16ee8b9a40ea`; argumento de caminho explícito `069bc16d046fd925622d4b4e0c14b8c231022b3a`.
- A execução de CI associada ao commit mais recente é a run `52044830176`, recém-enfileirada no momento desta anotação. As runs intermediárias foram canceladas pela fila/concurrency ao chegar commits subsequentes; isso não equivale a falha de compilação. Ainda não há resultado de build nem leitura real do pack nesta anotação.
- Limite importante: a CI pública não contém o `main.zpk` privado do usuário. Mesmo que o build/teste passe, o CTest pode marcar a etapa como skipped pela ausência de `out/x1/main.zpk`. A conclusão sobre `0x2110` só será fechada quando o executável de teste ler o pack convertido do usuário; não inferir o resultado antes disso.
- Próximo passo: aguardar/verificar a CI #52044830176; corrigir qualquer erro de compilação/link; depois disponibilizar uma execução local única, com caminho explícito para o `main.zpk`, apenas se a build e o binário de teste estiverem confirmados. Nenhuma ISO, arquivo de pack, texto extraído ou relatório foi commitado.


### 27/12/2026 — scanner portátil dos SEDs de ID 0x2110 validado no Windows

#### Implementação final

- O diagnóstico portátil está em `tests/test_x1_battle_sound_data.c`, registrado em `tests/CMakeLists.txt` como `test_x1_battle_sound_data`. Ele usa o leitor real de packs ZPK/ZFS e não liga nem inicia o driver de áudio, janela ou jogo.
- O programa aceita um argumento opcional `[path-to-main.zpk]`; sem argumento usa `X1_TEST_MAIN_PACK`. Para o pack particular do usuário, passar o caminho explícito.
- Antes de abrir os recursos via ZFS, chama `zfs_set_disc(files, ZFS_DISC_ALL)`. Isso é importante porque `zfs_open` inicia com tag 0 e poderia deixar invisível um recurso marcado para um disco específico.
- Inspeciona diretamente `data\\yamamoto\\snd\\sed\\mons007.bin` (obrigatório) e `mons005.bin` (controle opcional), validando cabeçalho, offsets, assinaturas SED/SWD e tamanhos.
- Varre também todas as entradas do `main.zpk` em `data\\yamamoto\\snd\\sed\\*.bin` e os SEDs comuns em `data\\sound\\sed\\*.SED` / `*.sed`. Isso é necessário porque `x1_ssd_SsdAddEffectData` deduplica pela chave global `file_id`: quando já há um SED registrado com o mesmo ID, retorna o ID existente sem comparar o conteúdo do novo SED.
- Para cada SED de `file_id=0x2110`, registra caminho, tag do disco, banco, `effect_count`, tamanho, IDs de banco, validade dos índices 2–14 e se as entradas são jogáveis, vazias ou malformadas. Compara todos os bytes dos SEDs com o mesmo ID e informa duplicatas idênticas ou conteúdo diferente, com metadados das ocorrências anteriores.
- A comparação de ocorrências entre tags diferentes deve ser interpretada com cuidado: tag 0 (comum) pode coexistir com uma tag de disco ativa; tags exclusivas de discos diferentes não necessariamente ficam carregadas na mesma sessão. O relatório mostra os valores numéricos para essa distinção.

#### CI #197 — commit b7fb48576092ad45ab667259300974ab9c4d4446

- Workflow: [run 52048332299](https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52048332299). Conclusão global: `success`.
- Job `windows-x86_64`: Configure, Build, Test synthetic disc converters, Release archive, Keep the release archive e Keep the X1 battle sound inspector — todos `success`.
- A compilação confirmou explicitamente `[2156/2468] Building C object tests/CMakeFiles/test_x1_battle_sound_data.dir/test_x1_battle_sound_data.c.obj` e `[2354/2468] Linking CXX executable tests\\test_x1_battle_sound_data.exe`.
- CTest executou 16 testes selecionados: 13 passaram, zero falharam, e três foram marcados `Skipped`. O novo `test_x1_battle_sound_data` foi corretamente `Skipped` porque o runner público não tem `out/x1/main.zpk`. Portanto, a CI validou a compilação e a integração CTest, **não** leu os SEDs do usuário.
- Artifact `x1-battle-sound-inspector`: ID `17951127974`, 87.411 bytes, não expirado. SHA-256 do ZIP publicado: `ae14c8271df5831de34161fc93ce22db42c608b6b53cd085a8a316bab57fe64a`. O arquivo dentro é `test_x1_battle_sound_data.exe`, publicado a partir de `build/release/tests/test_x1_battle_sound_data.exe`.
- O artifact de release `zohar-windows-x86_64` também foi publicado; nenhum release público/tag foi criado. O job agregado `release` foi `skipped`, como esperado para um push normal.
- Nenhum arquivo ISO, pack, conteúdo extraído, relatório local, CSV/JSON ou texto do jogo foi adicionado ao GitHub.

#### Próxima etapa operacional — leitura do pack convertido do usuário

- Baixar o artifact `x1-battle-sound-inspector` da run #197 e extrair o ZIP para `D:\\Zohar-MediaAudit\\x1-battle-sound-inspector`.
- Executar `test_x1_battle_sound_data.exe` com o pack já existente em `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\\converted\\main.zpk`.
- O programa é somente leitura. A saída necessária para a análise seguinte são as linhas `mons007.bin:`, `0x2110 match:`, `0x2110 standalone SED:`, `duplicate 0x2110` e o resumo `SED ID 0x2110 scan:`. Não pedir ISO, pack, log completo ou novos arquivos.
- Interpretação futura: (1) se MONS007 tiver `effect_count <= 14`, o próprio banco não cobre os índices do log; (2) se MONS007 tiver contagem maior, mas houver outro SED com o mesmo ID e bytes/conteúdo diferentes, investigar a ordem em que o driver registrou primeiro o ID e o estado dos bancos globais; (3) se todas as ocorrências de 0x2110 forem idênticas e cobrirem os índices, esta hipótese de colisão fica enfraquecida e a próxima análise deve rastrear qual ID/índice real chega à chamada e o ciclo de descarte/reuso do registro. Nenhum áudio deve ser substituído nem corrigido antes dessa leitura.

### 27/12/2026 — auditoria de continuidade após CI #197 e revisão do scanner SED

#### Estado real do fork e da branch

- Fork consultado: `mYagoSec/project-zohar-ptbr`; branch de trabalho: `work/ptbr-compat`.
- Antes desta atualização documental, HEAD da branch: `3c84def82d20b16222413d648ef85055cbe67413` (`docs: record validated SED collision inspector`). Commit de código imediatamente anterior: `b7fb48576092ad45ab667259300974ab9c4d4446`.
- `main` permanece em `edad942ec37448c0740d9e282a8aaea24f88583e`. Comparação `main...work/ptbr-compat`: 458 commits ahead, 0 behind; merge base continua sendo o SHA de `main`. Não houve merge, rebase, force-push nem alteração de base.
- Nenhuma alteração de código foi necessária nesta sessão. A única gravação feita após a auditoria é esta atualização do handoff na branch de trabalho.

#### Auditoria upstream

- Release mais recente confirmada: `0.4.3`, publicada em 25/12/2026; tag `0.4.3` aponta para `f8e8c02472da5eb6b4abe4760f24a410da150d97`. A listagem atual de tags não mostrou versão posterior.
- O `main` upstream está um commit à frente dessa tag: `86cafef3273c5b1a5d5893cb112c345bb9491df3`, “Keep PS2 identity root matrix on hidden actor joint abort”.
- A comparação upstream `0.4.3...main` contém somente `games/x1/src/main/jnt.c` e `tests/test_x1_actor.c`. Os dois arquivos na branch `work/ptbr-compat` foram comparados integralmente com os arquivos do upstream `main`: conteúdo idêntico e blob SHA idêntico (`jnt.c`: `150a2218d94932e5017493539a28f9424f729e79`; `test_x1_actor.c`: `08750a05fe83a591fb978165ed23c39cb6282415`). Portanto, a correção X1 mais recente já está presente; não há port adicional pendente. Nenhuma escrita foi feita no repositório original.

#### CI #197 e artefato do scanner

- Run #197: `52048332299`, commit `b7fb48576092ad45ab667259300974ab9c4d4446`, branch `work/ptbr-compat`; conclusão global `success`. Job Windows `success`; job separado `release` `skipped`.
- Os logs confirmam a compilação de `test_x1_battle_sound_data.c` e o link de `tests\\test_x1_battle_sound_data.exe`.
- O CTest executou 16 testes selecionados: 13 passaram, 0 falharam e 3 foram ignorados. A lista de ignorados foi `test_x1_battle_sound_data`, `test_text_forms` e `test_zr_image_replace_default`. O scanner foi ignorado porque o runner público não possui o `main.zpk` local. Assim, esta CI valida compilação, link e registro do teste, mas **não** inspeciona o pack privado.
- Artefato `x1-battle-sound-inspector`: ID `17951127974`, ZIP de 87.411 bytes, SHA-256 `ae14c8271df5831de34161fc93ce22db42c608b6b53cd085a8a316bab57fe64a`. O ZIP foi baixado nesta sessão e a integridade foi validada (`unzip -t` sem erros). Contém apenas `test_x1_battle_sound_data.exe`, 203.264 bytes; SHA-256 do EXE `f2107d9a1daa5970b59717b84e7a67e9b1c376450a32ba29f92c1dc5f9b61d92`.
- A inspeção do artefato e os testes de CI não acessaram a ISO ou o `main.zpk` do usuário.

#### Revisão técnica do scanner e da origem de `SSD_ERROR_EFFECT_INDEX`

- Foram revisados `tests/test_x1_battle_sound_data.c`, seu registro em `tests/CMakeLists.txt`, `games/x1/include/ssd/ssd_sec.h`, `games/x1/include/ssd/ssd_err.h`, `games/x1/src/audio/ssd/ssd_sec.c`, `games/x1/src/main/ssd_1.c` e os caminhos de carregamento/transferência em `games/x1/src/main/xgl_sound.c` e `games/x1/src/ov01/snd.c`.
- A implementação de `x1_ssd_SsdAddEffectData` retorna imediatamente quando `x1_ssd_SsdCheckEffectData(effect->file_id)` encontra um ID já registrado; o conteúdo do novo SED não é comparado nem registrado. A consulta posterior em `x1_ssd_SsdPlayEffectParam` localiza o primeiro registro pelo `file_id` e retorna `SSD_ERROR_EFFECT_INDEX (-19)` quando o índice é maior ou igual ao `effect_count` desse registro.
- Os offsets lidos pelo scanner correspondem ao layout declarado de `SsdEffectData`: `file_id` em `0x0e`, `effect_count` em `0x1a` e `bank_id` em `0x1c`. A hipótese de colisão de conteúdo entre SEDs com ID `0x2110` está, portanto, fundamentada no comportamento real do driver; ainda não está comprovada nos dados do usuário.
- O scanner monta a leitura ZFS com `ZFS_DISC_ALL`, examina diretamente `mons007.bin` e o controle opcional `mons005.bin`, e percorre SEDs de containers de batalha e SEDs standalone de sistema. A inspeção permanece somente leitura; nenhum áudio foi alterado.

#### Próximo passo pendente

- O único passo que ainda depende do ambiente local é executar o EXE validado contra `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\\converted\\main.zpk`.
- O EXE foi disponibilizado nesta sessão como artefato extraído da CI #197. O caminho real onde o usuário o salvará depende do download local; o diretório de destino sugerido é `D:\\Zohar-MediaAudit\\x1-battle-sound-inspector`.
- Compartilhar apenas as linhas agregadas `mons007.bin:`, `0x2110 match:`, `0x2110 standalone SED:`, `duplicate 0x2110`, as linhas de limites/estado dos índices 2–14 e `SED ID 0x2110 scan:`. Não compartilhar ISO, pack, arquivos de som, dumps, JSON, CSV, texto extraído ou log integral.
- Não corrigir, substituir nem editar áudio até que a saída do scanner determine se MONS007 tem contagem insuficiente, se há conteúdo conflitante com o mesmo ID, ou se a hipótese de colisão deve ser descartada. Nenhum novo teste de batalha deve ser solicitado antes dessa leitura.

### 27/12/2026 — leitura local do SED 0x2110, rastreamento dos slots e ampliação do inspetor para SWD

#### Saída real do scanner CI #197 fornecida pelo usuário

- O executável `test_x1_battle_sound_data.exe` da CI #197 foi executado pelo usuário, somente leitura, contra o `main.zpk` convertido já existente. Código de saída: 0. Nenhum arquivo do jogo foi modificado.
- `mons007.bin` contém três pares SED/SWD: IDs `0x28b2`, `0x27b2` e `0x21b2`; nenhum usa `file_id=0x2110`.
- `mons005.bin` contém quatro pares (IDs `0x0882`, `0x0782`, `0x0182`, `0x0282`); nenhum usa `file_id=0x2110`.
- A varredura completa encontrou 535 containers de batalha, duas ocorrências de SED `file_id=0x2110`, zero registros de container/banco malformados e uma divergência de bytes:
  - `data\\yamamoto\\snd\\sed\\km_wp1.bin`, banco de container 0, SED `effect_count=2`, SED bank_id `0x2110`, SWD bank_id `0x2110`, SED size 84.
  - `data\\yamamoto\\snd\\sed\\etko01.bin`, banco de container 0, SED `effect_count=2`, SED bank_id `0x2110`, SWD bank_id `0x2110`, SED size 104.
  - Os bytes SED são diferentes. Ambos têm contagem 2, logo o índice 2 já é inválido nos dois conjuntos. Os índices 2–14 do log não cabem em nenhum deles.
- Conclusão comprovada: o SED `0x2110` que aparece no log não pertence diretamente ao container-base `mons007.bin`. A associação inicial ao MONS007 veio do momento do log, não do arquivo-base do inimigo.

#### Rastreamento da cadeia de execução e dos identificadores

- `SSD_ERROR_EFFECT_INDEX (-19)` é emitido por `x1_ssd_SsdPlayEffectParam` quando o índice inferior do effect ID é maior ou igual ao `effect_count` do SED global encontrado pelo file ID.
- `x1_sndConvHitSe` retorna 2 para o som de impacto normal. `x1_scenarioBatExecMain` soma esse valor ao `hitIndex` do alvo e incrementa o contador depois do acerto. Isso é compatível com as solicitações crescentes 2–14 do log; o primeiro pedido já falha para qualquer SED de contagem 2.
- `x1_sndSePlay` escolhe um slot físico por `x1_sndBankGet`, chama `x1_xglSoundEffectNormalID` e imprime `<< SE Play bank=%d id=%d no=%d ... >>`. `bank` nessa linha é o slot físico de áudio; não é o índice do banco 0 mostrado pelo inspetor de containers.
- `x1_xglSoundEffectNormalID` converte o slot físico no handle guardado em `x1_SoundWork.effect_banks[slot].handle` e monta o effect ID como `handle << 16 | index`. O handle devolvido por `x1_SsdAddEffectData` é o file ID do SED.
- A resolução de nomes em `x1_dataSndSeNameGet` distingue sons por personagem/inimigo e por técnica. Para um personagem jogável, o tipo 17 pode formar o nome `km_wp1` (prefixo KM mais o nome de meio WP1). Para inimigos, tipos de técnica 3+ podem usar o SPID da técnica via `x1_sefGetEffectName`, em vez do nome-base `mons007`; `etko01` pode, portanto, ser uma entrada de técnica e não o banco-base do MONS007. A técnica específica e seu `seType` ainda não foram provados pela saída de scanner.
- O driver SED mantém uma lista global por `file_id`: se um segundo SED com o mesmo ID for adicionado, `x1_ssd_SsdAddEffectData` devolve o handle já registrado sem comparar nem substituir os bytes. O driver SWD mantém uma lista global por `bank_id` e também reutiliza um banco existente sem comparar o payload. Como os dois arquivos encontrados declaram ambos SED file_id/bank_id e SWD bank_id `0x2110`, existe risco de dois slots físicos diferentes receberem o mesmo handle e partilharem o primeiro SED/SWD carregado. Se um slot descartar esse handle, também é necessário considerar o ciclo de vida compartilhado. A coexistência e a ordem de carregamento em runtime ainda precisam ser confirmadas.
- Para confirmar qual caminho estava ativo na batalha já registrada, a próxima análise deve usar apenas as linhas existentes `<< SE Play bank=... id=... no=... >>` imediatamente próximas das mensagens `Ssd function error`. Não pedir outra batalha nem log completo.

#### Alteração do inspetor para comparar os SWDs pareados

- Commit de código na branch `work/ptbr-compat`: `5dd0f0d80f02c7d45ddc5b03e2b2b133f0e9b794`, `test: inspect conflicting SWD payloads for shared bank IDs`.
- `tests/test_x1_battle_sound_data.c` agora guarda e compara também os bytes SWD pareados às ocorrências SED `0x2110`. Cada correspondência imprime SWD size, bank_id e FNV64; a linha de duplicata distingue bytes SED e bytes SWD idênticos/divergentes. Nenhum driver, arquivo de áudio ou recurso do jogo foi alterado.
- A comparação SWD não foi ainda executada no `main.zpk` do usuário. O executável CI #197 é antigo e **não** contém essa ampliação; não o reutilizar para responder à questão SWD.

#### CI #198 — estado confirmado no momento desta anotação

- Run #198: `52057178532`, commit `5dd0f0d80f02c7d45ddc5b03e2b2b133f0e9b794`, branch `work/ptbr-compat`.
- Job Windows `160961583277`: `Configure` concluído com `success`; `Build` ainda `in_progress` (iniciado em `2026-12-27T04:35:31Z`). `Test synthetic disc converters`, `Release archive` e `Keep the X1 battle sound inspector` ainda `pending`.
- Não existe conclusão global, resultado de CTest ou artifact novo confirmado nesta anotação. A CI #198 não deve ser descrita como aprovada enquanto esses estados não mudarem.
- O job está em andamento; esta atualização do handoff é documental e foi gravada com marcador `[skip ci]` para não gerar um novo push de CI que cancele a execução #198.

#### Auditoria upstream complementar

- A comparação upstream `0.4.1...0.4.3` contém 18 commits e 65 arquivos alterados no conjunto de Episodes I–III.
- Os arquivos X1 centrais de áudio `games/x1/src/ov01/snd.c`, `games/x1/src/main/xgl_sound.c`, `games/x1/src/audio/ssd/ssd_sec.c`, `games/x1/src/audio/ssd/ssd_wave.c`, `games/x1/src/main/ssd_1.c`, `games/x1/include/ssd/ssd_sec.h`, `games/x1/include/ssd/ssd_wave.h` e `games/x1/src/audio/ssd/ssd_data.c` foram comparados com `OpokXeno/project-zohar:main`: todos têm conteúdo e blob SHA idênticos.
- Também estão idênticos `games/x1/src/main/xgl_font.c`, `games/x1/port/x1_debug_tester.c`, `games/x1/include/x1_debug_actions.h`, `games/x1/port/x1_module.c`, `tests/test_x1_font_hd_shadow.c`, `tests/test_x1_sound_game.c`, `tests/test_x1_sound.c`, `docs/x1/sound.md`, `games/x1/src/main/jnt.c` e `tests/test_x1_actor.c`.
- `tests/CMakeLists.txt` difere devido aos testes e ferramentas adicionais do fork, mas conserva o registro de `test_x1_font_hd_shadow` do upstream. Não foi encontrada atualização X1 de 0.4.2/0.4.3 pendente para portar. Nenhuma escrita foi feita no upstream e nenhuma mudança de Episode II/III foi importada.

#### Próximos passos

1. Verificar a conclusão real da CI #198. Se falhar, ler os logs do build e corrigir o problema antes de fornecer executável. Se passar, baixar o artifact `x1-battle-sound-inspector` daquela run, validar ZIP/EXE e entregar o novo comando PowerShell.
2. Executar o novo inspetor, somente leitura, contra o mesmo `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\\converted\\main.zpk`. A saída necessária são as linhas `0x2110 match:`, `duplicate 0x2110` e `SED ID 0x2110 scan:`, agora incluindo o estado dos SWDs. Não enviar ISO, pack ou arquivos de áudio.
3. Examinar as linhas existentes `<< SE Play bank=... id=... no=... >>` ao redor do `SSD_ERROR_EFFECT_INDEX` para determinar o slot físico, se o som veio da técnica do inimigo ou do personagem e se as ocorrências `km_wp1`/ `etko01` coexistiram. Não pedir nova batalha.
4. Não alterar o driver, remapear IDs, substituir áudio ou editar packs antes de provar o caminho de carregamento, o resultado SWD e a necessidade de compatibilidade. Registrar qualquer resultado novo neste handoff.

### 27/12/2026 — CI #198 concluída e inspetor SED/SWD validado

#### Resultado real da CI #198

- Workflow run #198: `52057178532`, head commit `5dd0f0d80f02c7d45ddc5b03e2b2b133f0e9b794`, URL `https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52057178532`. Conclusão global: `success`.
- Job `windows-x86_64`: `success`. Etapas `Configure`, `Build`, `Test synthetic disc converters`, `Release archive`, `Keep the release archive` e `Keep the X1 battle sound inspector` terminaram com sucesso. O job agregado separado `release` ficou `skipped`; nenhum GitHub Release ou tag foi criado.
- Os logs confirmam a compilação de `tests\\test_x1_battle_sound_data.c.obj` e o link de `tests\\test_x1_battle_sound_data.exe`.
- CTest executou 16 testes selecionados: 13 passaram, 0 falharam e 3 foram marcados `Skipped`: `test_x1_battle_sound_data`, `test_text_forms` e `test_zr_image_replace_default`. O novo inspetor foi compilado e vinculado, mas o teste foi corretamente ignorado no runner público porque ele não contém o `main.zpk` local do usuário. A CI valida o build, o link e a integração CTest; não lê o pack privado.

#### Artefato atualizado do inspetor

- Artifact `x1-battle-sound-inspector`: ID `17955731195`, ZIP 88.188 bytes, não expirado.
- SHA-256 do ZIP: `949610670b590bafa49e8abc097c3650f54953cafebb4d0e87e55ba7714138d9`.
- Conteúdo: somente `test_x1_battle_sound_data.exe`, 204.800 bytes. SHA-256 do EXE: `5676bf68576723cd24303af54dfc3e3c1d2475cb9c6ed442fb400244876dea1a`.
- O ZIP foi baixado nesta sessão, `unzip -t` terminou sem erros e o EXE foi extraído/verificado. O scanner desta build compara também os bytes SWD pareados dos SEDs que têm file_id `0x2110`.
- O artifact de build não contém ISO, `main.zpk`, áudio extraído ou conteúdo protegido dos jogos.

#### Estado do fork depois da CI

- O commit de código permanece `5dd0f0d80f02c7d45ddc5b03e2b2b133f0e9b794`. O HEAD atual da branch inclui somente as atualizações documentais posteriores; `main` continua em `edad942ec37448c0740d9e282a8aaea24f88583e`.
- Antes desta correção documental, `main...work/ptbr-compat` estava 462 commits ahead, 0 behind. Este commit corretivo também ficará na branch de trabalho, levando a comparação para 463 commits ahead, 0 behind; merge base inalterado. Nenhum merge, rebase, force-push ou alteração de base.
- A atualização documental deste resultado usa `[skip ci]` para não iniciar uma segunda build limpa desnecessária. Nenhum código foi alterado depois do commit validado pela CI #198.

#### Próximo passo local

- O usuário pode substituir o inspetor anterior em `D:\\Zohar-MediaAudit\\x1-battle-sound-inspector` pelo EXE da CI #198, validando o SHA-256 acima, e executar novamente contra `D:\\Zohar-MediaAudit\\x1-visual-runtime-ci154-8ec3db730a224e668aaa2d6654207196\\converted\\main.zpk`.
- Compartilhar somente as linhas `0x2110 match:`, `duplicate 0x2110` e `SED ID 0x2110 scan:`, além de tamanho/hash SWD impressos por cada correspondência. Não enviar ISO, `main.zpk`, bancos SED/SWD, dumps nem log integral.
- Em separado, usar as linhas já existentes `<< SE Play bank=... id=... no=... >>` próximas do `SSD_ERROR_EFFECT_INDEX` na batalha anterior. Elas identificam o slot físico e o `seType` que encaminhou o índice. Não pedir nova batalha.
- A investigação ainda não prova a ordem de carregamento nem que os dois recursos estiveram simultaneamente residentes. Não remapear IDs nem alterar o driver antes de combinar a comparação SWD com as linhas do runtime. Nenhum áudio ou pack foi alterado nesta etapa.


### 27/12/2026 — Resultado local: colisão de conteúdo SED e SWD em 0x2110

#### Saída confirmada pelo usuário

- O novo inspetor foi executado localmente em modo somente leitura contra o mesmo main.zpk. Resultado: 535 battle containers, exatamente 2 SEDs correspondentes a file_id=0x2110, 1 conflito distinto de bytes SED/SWD e 0 registros de container/bank malformados. INSPECTOR_EXIT_CODE=0.
- mons007.bin (125.244 bytes) contém somente os pares SED/SWD 0x28b2, 0x27b2 e 0x21b2; não contém um SED 0x2110.
- mons005.bin (182.392 bytes) contém somente 0x0882, 0x0782, 0x0182 e 0x0282; também não contém um SED 0x2110.
- Correspondência data\yamamoto\snd\sed\km_wp1.bin: tag 0x00000000, bank 0, SED effect_count=2, SED size 84, SED bank_id 0x2110; SWD size 259.200, SWD bank_id 0x2110, FNV64 0x65ed263da2fe5a6d.
- Correspondência data\yamamoto\snd\sed\etko01.bin: tag 0x00000000, bank 0, SED effect_count=2, SED size 104, SED bank_id 0x2110; SWD size 222.464, SWD bank_id 0x2110, FNV64 0xa134176116942d9d.
- O inspetor confirmou DIFFERENT SED CONTENT; DIFFERENT SWD CONTENT entre as duas variantes. O SED de cada uma tem effect_count=2; portanto o primeiro índice 2 registrado no log está fora do intervalo para ambas. As faixas verificadas 2..14 não contêm entradas válidas em nenhuma das variantes.
- As duas ocorrências partilham tanto file_id do SED quanto bank_id do SWD, mas têm tamanhos e bytes diferentes nos dois payloads. Isso confirma uma colisão de identidade e conteúdo nos recursos do pack, não apenas uma duplicação idêntica.

#### Consequência técnica e limites da evidência

- O código X1 auditado mantém os registros SED e SWD em registries globais indexados por file_id e bank_id, respectivamente. Quando o ID já existe, os caminhos x1_ssd_SsdAddEffectData e x1_ssd_SsdAddWaveData retornam/reutilizam o registro existente em vez de comparar/substituir o conteúdo novo.
- Assim, se km_wp1.bin e etko01.bin forem efetivamente enviados ao SSD enquanto um registro com ID 0x2110 ainda estiver residente, o segundo recurso pode receber o handle/dados do primeiro, tanto no lado SED quanto no SWD. A colisão também torna plausível que dois slots físicos diferentes compartilhem o mesmo handle global.
- Os dois recursos têm effect_count=2, e a implementação de reprodução rejeita index >= effect_count com SSD_ERROR_EFFECT_INDEX (-19). Isso explica diretamente o erro para o índice 2, independentemente de qual das duas variantes tenha sido usada naquele pedido.
- A saída local não prova que os dois arquivos foram carregados simultaneamente na batalha, qual foi carregado primeiro, qual variante estava ativa no momento do erro ou se ocorreu uso de handle após descarte. Não afirmar coexistência em runtime nem escolher um remapeamento com base apenas no scan do pack.
- A associação temporal com mons007.bin continua sem significar que 0x2110 esteja dentro desse container: o scan confirma o contrário. etko01.bin é uma variante encontrada noutro caminho do pack; a origem e o slot físico em runtime ainda dependem do log de reprodução.

#### Próximo passo — somente log de runtime já existente

- Examinar as linhas << SE Play bank=... id=... no=... >> imediatamente próximas de SSD_ERROR_EFFECT_INDEX no log da batalha já executada. O campo bank identifica o slot físico; id identifica o seType; no identifica o índice solicitado. Isso permite cruzar o erro com a resolução da técnica do inimigo ou do som de personagem.
- Não pedir ao usuário para repetir a batalha. Não pedir ISO, main.zpk, bancos SED/SWD, dumps ou log integral; solicitar apenas as linhas filtradas pertinentes caso elas ainda não estejam disponíveis.
- Até essa correlação, não alterar driver, IDs, arquivos de áudio, packs ou lógica de carregamento. Nenhum desses itens foi modificado nesta etapa.

### 27/12/2026 — Correlação do log de batalha com o handle SED efetivamente enviado

#### Captura de runtime que está disponível na conversa

- Foi revisado integralmente o texto de runtime compartilhado em `Texto colado(20261226-164120).txt`. Ele contém a batalha com MONS007 e suas linhas `SE Play`, mas **não contém** `Ssd function error`, `SSD_ERROR_EFFECT_INDEX`, `-19`, `0x2110` ou os detalhes `0x21100002..0x2110000e`. Portanto, esta captura não é o trecho que originou os erros anotados acima.
- Na ação `ATK tid=272` de MONS007, a captura mostra `sndSeTrans: 8626 8626`, seguida de `SE Play bank=2 id=3 no=1` e `no=2`.
- `x1_xglSoundSendSed` retorna o valor de `x1_SsdAddEffectData`; a implementação de `x1_ssd_SsdAddEffectData` retorna o `file_id` do SED. Assim, 8626 decimal = `0x21B2`. O inspetor local confirmou que o terceiro par de `mons007.bin` (índice de container 2) usa precisamente SED/SWD ID `0x21B2`. A transferência e a reprodução desta ação específica correspondem a `0x21B2`, não a `0x2110`.
- Isto confirma que a associação temporal à batalha de MONS007 não basta para atribuir os erros `0x2110` àquela ação. Não foi encontrado um erro -19 na captura disponível.

#### Reavaliação do risco de colisão entre km_wp1.bin e etko01.bin

- A resolução de nomes já auditada sugere que `km_wp1` usa `seType=17`; `x1_sndBankGet` envia sons de personagem com IDs 5..22 ao slot físico 2.
- Se `etko01` for a fonte dinâmica de técnica de inimigo suspeitada, os `seType` 3..7 de inimigos também são enviados ao slot físico 2 por `x1_sndBankGet`. A associação exata de `etko01` a um `seType` de runtime ainda não foi provada.
- `x1_xglSoundSendSed` para o mesmo slot para os efeitos, descarta o handle SED anterior e só então adiciona o novo SED. `x1_xglSoundSendSwd` faz o equivalente para o banco SWD. Portanto, a duplicidade de ID entre esses dois arquivos, se ambos forem usados apenas pelo slot físico 2, não demonstra por si só que os dois registros permaneçam simultaneamente residentes em slots diferentes. O risco global de alias entre slots continua tecnicamente possível, mas não está demonstrado para este par.
- A falha de índice continua explicável de forma direta: ambas as variantes `0x2110` têm `effect_count=2`, logo a solicitação de índice 2 ou superior é rejeitada pelo driver. Ainda falta identificar qual ação e qual arquivo estavam ativos quando o driver recebeu `0x21100002`.
- Não alterar o driver, remapear IDs, trocar recursos, ou editar packs com base apenas nesta duplicidade do scanner. Nenhum arquivo de áudio ou pack foi modificado.

#### Próxima evidência necessária — log já existente, sem repetir a batalha

- A captura de texto atualmente disponível não contém o bloco de erro. A próxima correlação depende somente do trecho do arquivo real `runtime-profile\data\logs\zohar.log` em volta de `Ssd function error` / `0x21100002`, incluindo as linhas vizinhas `SE Play`, `sndSeTrans`, `dataSndSeLoad` e `NBread` que existirem.
- Solicitar/compartilhar apenas esse trecho filtrado, idealmente até 10 linhas antes e 10 depois do erro. Não pedir outra batalha, ISO, `main.zpk`, bancos SED/SWD, dumps ou log integral.
- Até essa correlação, o estado é: origem dos dois SEDs candidatos e seus índices inválidos confirmados; uso de `0x21B2` na ação específica do MONS007 confirmado; vínculo do erro -19 a uma das variantes `0x2110` em runtime ainda não identificado.

### 27/12/2026 — Log de runtime recuperado: erro 0x2110 correlacionado ao banco físico 2

#### Captura examinada

- O usuário localizou dois logs no perfil de validação criado em 26/12/2026: zohar.log (84.958 bytes, atualizado às 22:08) e zohar.1.log (88.398 bytes, atualizado às 14:10). Apenas zohar.log contém o erro; zohar.1.log não contém nenhum dos identificadores pesquisados.
- A captura vem de D:\\Zohar-MediaAudit\\zohar-mod-validation-profile-ffa1950b66ed459f8c85f4a24613e318\\data\\logs\\zohar.log. O trecho relevante está nas linhas 613–687 do arquivo.
- Sequência inicial:
  - 5655.295: sndSeTrans: 8464 8464, isto é, os handles retornados são 0x2110.
  - 5655.307: SE Play bank=2 id=17 no=1.
  - 5658.673: SE Play bank=2 id=17 no=2.
  - 5658.679: sndSeTrans: 10162 10162, isto é, os handles retornados são 0x27B2.
  - 5658.704: Ssd function error: -19,0x21100002.
  - 5658.707: SE Play bank=4 id=2 no=1.
- Depois disso, as chamadas SE Play bank=2 id=17 avançam de no=3 até no=14, e os erros correspondentes avançam de 0x21100003 até 0x2110000e. O primeiro índice rejeitado é 2; todos os índices seguintes dessa sequência também são rejeitados.
- A sequência de 0x2110 já não é hipotética: o SSD recebeu pedidos de reprodução com file ID 0x2110 e índices 2–14 durante a ação de dano do MONS007. Não é necessário pedir outra batalha para provar o erro.

#### Correlação com os slots físicos e reinterpretação de 0x27B2

- Em snd.c, x1_sndSeTrans chama x1_sndBankGet para selecionar o slot físico e registra os dois handles retornados por x1_xglSoundSendSed e x1_xglSoundSendSwd. Portanto, as linhas sndSeTrans: 8464 8464 e 10162 10162 representam resultados dos envios SED/SWD, não o número do seType.
- x1_sndBankGet envia o som id=17 de uma unidade de jogador não-AGWS ao slot físico 2. O tipo 17 de KOS-MOS é compatível com a resolução do nome km_wp1; as linhas anteriores também registram o carregamento de kosm_wp1.bin e kos_bw01.bin. Isso aponta fortemente para km_wp1 como origem da primeira transferência 0x2110, embora o runtime não imprima diretamente o nome do arquivo SED na linha sndSeTrans.
- O som de dano id=2 usa os slots físicos 4–6, começando pelo slot 4 quando ainda está livre. A reprodução imediatamente posterior, SE Play bank=4 id=2 no=1, é coerente com a segunda transferência 0x27B2 e está em outro slot físico. Portanto, 0x27B2 não substituiu o handle 0x2110 do slot 2 e não explica os pedidos inválidos desse slot.
- A colisão global de identidade entre km_wp1.bin e etko01.bin, ambos com SED file_id/SWD bank_id 0x2110 e conteúdos diferentes, continua sendo um risco de dados independente. Esta captura identifica o caminho de reprodução no slot 2, mas não demonstra qual dos dois payloads 0x2110 foi o primeiro registrado no SSD. A proximidade com kosm_wp1.bin e o seType 17 favorece km_wp1, sem tornar a identificação do payload byte-a-byte definitiva.
- As mensagens >>>> SetTrans err que surgem nas repetições não demonstram falha ao transferir 0x27B2. Em snd.c, essa mensagem é emitida especificamente quando se tenta transferir novamente o som de dano id=2 para um slot de dano que já foi marcado como utilizado. Isso corresponde à supressão de transferências duplicadas do efeito de dano durante os golpes subsequentes.

#### Causa demonstrada e limites

- O driver rejeita o índice quando index >= effect_count. O inspetor local já confirmou effect_count=2 para as duas variantes encontradas com ID 0x2110 (km_wp1.bin e etko01.bin). Logo, o índice 1 é válido, enquanto 2–14 estão fora do intervalo.
- A captura demonstra que o caminho bank=2/id=17 solicita no=1 inicialmente e, durante a sequência de golpes, solicita no=2…14 usando o handle 0x2110. Isso liga diretamente o SSD_ERROR_EFFECT_INDEX (-19) ao descompasso entre os índices pedidos pelo jogo e a contagem declarada pelo SED 0x2110.
- x1_sndConvHitSe retorna 2 para o impacto normal e x1_scenarioBatExecMain soma esse valor ao hitIndex do alvo. Essa lógica é consistente com a sequência crescente no=2…14 observada. A causa imediata do erro está demonstrada; ainda é preciso determinar se o comportamento correto é limitar/transformar o índice, corrigir o mapeamento de seType/arquivo ou recuperar um SED correto que contenha os efeitos esperados.
- Não alterar o driver, não aumentar artificialmente effect_count, não remapear globalmente o ID 0x2110 e não substituir áudio antes de concluir a auditoria do chamador e do recurso esperado. Nenhum arquivo do jogo, SED, SWD ou pack foi alterado nesta etapa.

#### Próximo passo — auditoria estática, sem nova batalha

1. Seguir x1_scenarioBatExecMain, x1_sndConvHitSe e o caminho que escolhe seType=17 para estabelecer por que a sequência de hits requisita 2…14.
2. Confirmar no recurso de origem e no main.zpk convertido se km_wp1.bin está preservado com effect_count=2 e se esse é realmente o SED esperado para o ataque de KOS-MOS.
3. Examinar se o uso de hitIndex deveria ser limitado ao número de efeitos do SED ou se a seleção do arquivo está incorreta. Qualquer correção deve preservar os índices e sons que existem no jogo, sem silenciar ou trocar efeitos por tentativa.
4. Não pedir nova batalha ao usuário. A captura existente já comprova a sequência de erro. Atualizar este handoff novamente quando a causa de seleção/contagem tiver uma conclusão estática suficiente para justificar uma correção.

### 27/12/2026 — Foco retomado na tradução PT-BR do Episode I; áudio estacionado

- O usuário reforçou que o objetivo principal continua sendo integrar a tradução PT-BR já existente na ISO de Episode I. A investigação de áudio/SED iniciada por causa de um log antigo foi uma trilha paralela e fica **estacionada**: não continuar auditoria, instrumentação ou correção de som sem solicitação explícita. O erro registrado permanece apenas como problema conhecido.
- A ordem de trabalho volta a ser cobertura da tradução: tabelas de texto do executável, dados/cenas, fontes/glyphs e recursos visuais traduzidos. Não retraduzir conteúdo que não exista em PT-BR na ISO.
- Gates de preservação já concluídos e não devem ser repetidos sem motivo:
  - 929/929 recursos selecionados de dados/texto/cenas do main pack comparados byte a byte com a ISO.
  - 236/236 recursos selecionados de mídia (PSS/IPU e CAP quando presente) comparados byte a byte, com resultado `ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL`.
  - O gate selecionado de identidade visual também teve resultado byte-idêntico; a análise estrutural UML originou o resolvedor validado por CI #129, mas o teste visual consolidado dentro do U.M.N. em perfil isolado continua separado e ainda não foi declarado concluído.
- Próxima lacuna de texto já identificada: OV10 / Card Game. O mapa estático v2 cobre **295 de 416 chaves** (11 endereços em `.rodata` + 284 arrays estáticos registrados em `.data`); cinco células registradas continuam sem prova suficiente e 121 chaves permanecem fora do mapa. O dump local existente de 22/12 contém 8.660 linhas, incluindo 564 linhas OV10, mas o mapa v2 ainda não foi aplicado a esse dump e o adaptador real ainda não foi executado com essa expansão.
- Foi preparado fora do repositório o utilitário local `run-x1-ov10-refresh.ps1` (SHA-256 `805317cfefe6083e8aa95daaf5fbe520c0d7a23056042fa64d84b77bc8f85c08`). Ele usa o dump local existente; exporta somente `text/card-game.csv` dos dados instalados para uma pasta temporária; baixa sete fontes do commit imutável `1f70172bdae733a9edbd0a3379721aec30d1b380` e valida cada Git blob SHA; gera o relatório OV10 e um CSV candidato novo com o `txcodec.py` real, sem `--include-hidden` nem `--allow-warnings`. O utilitário não altera o checkout local, a ISO, os packs ativos ou os rascunhos anteriores; não executa `zmod diff/check`, pack, instalação ou gameplay.
- Depois do resumo local OV10, revisar os 121 IDs ainda não cobertos e os motivos de recusa. Não desbloquear `hide/lock` em lote, não aceitar warnings de codec sem revisão e não promover o candidato até validar `zmod diff` e `zmod check` com a base correta.
- Estado de segurança desta etapa: nenhuma alteração de áudio, ISO, pack do jogo ou recurso protegido; nenhuma escrita em upstream ou `main`; nenhum merge/rebase/force-push. Toda a retomada de trabalho segue apenas em `mYagoSec/project-zohar-ptbr:work/ptbr-compat`.

### 27/12/2026 — OV10 extraction selector corrected after zero-file result

- User ran the first local helper in a fresh temporary directory. `zmod extract` returned exit code 0 but reported `0 selected game files` and wrote 0 bytes. The helper correctly stopped because `text/card-game.csv` was absent; bridge and adapter stages did not run. This is a selector mismatch, not a missing OV10 translation table or an error in the installed packs.
- Root cause confirmed in the Zohar 0.4.2 source:
  - `zmod extract <folder> [pattern...]` patterns select **game source paths**, not the generated output CSV path.
  - `games/x1/convert/x1_text_forms.cpp` defines OV10 as unit `ov10` whose output is `card-game.csv`.
  - The source path for that table is generated by `table_key(u)` as `text\\ov10.en.txt`; the exported CSV destination remains `text/card-game.csv`.
  - Therefore the correct selector is `text/ov10.en.txt`, while the output file check must remain `<destination>\\text\\card-game.csv`.
- Corrected local-only helper: `run-x1-ov10-refresh.ps1`, now saved as UTF-8 with BOM and Windows CRLF. SHA-256: `7beb88096d6a3dd8900f821fa1eba0181d74fe424c359276d70c1b40ab17b142`. It changes only the source-pattern argument and its diagnostic text; all pinned source blob checks and all stage safety guards remain intact.
- The first failed work folder remains local at `%TEMP%\\x1-ov10-refresh-9c3ff21d13934153ae3ecfc45c4175b7\\`; it should be retained until the corrected run succeeds or its small logs are no longer needed. The corrected helper creates a new unique work folder and does not reuse it.
- No ISO, active pack, prior translation draft, repository checkout or game data was changed by the failed attempt. The audio investigation remains parked; this continuation is exclusively about Episode I translation coverage.
- Next: run the corrected helper once. It should select the OV10 source table `text/ov10.en.txt` and produce `text/card-game.csv` in the temporary base tree. If it still returns zero, stop and inspect only the short zmod stdout/stderr logs locally; do not proceed to bridge/adapter on an empty base.

### 27/12/2026 — OV10 bridge aplicado ao dump local; candidato isolado aguardando revisão

#### Resultado local reportado pelo usuário

- Executado o helper versionado `run-x1-ov10-refresh-v2-20261227.ps1`; SHA-256 confirmado localmente: `7beb88096d6a3dd8900f821fa1eba0181d74fe424c359276d70c1b40ab17b142`. O nome versionado evita confusão com as cópias anteriores.
- A extração somente leitura agora selecionou a origem correta `text/ov10.en.txt` e gerou a saída `text/card-game.csv`: um arquivo, 86.436 bytes. A tabela-base contém 416 linhas.
- O dump local existente contém 8.660 linhas, das quais 564 pertencem a OV10. O mapa/bridge encontrou 128 linhas correspondentes; as 128 foram mapeadas sem linhas não resolvidas/ambíguas e sem conflitos de chave.
- O adaptador usou o `txcodec.py` real, sem `--include-hidden` e sem `--allow-warnings`: 120 linhas codificadas, 8 recusadas, zero warnings, 8 linhas ocultas observadas, 5 linhas bloqueadas recusadas e zero linhas ocultas incluídas.
- O CSV candidato foi criado em uma pasta temporária isolada. Caminho do workroot desta execução: `%TEMP%\\x1-ov10-refresh-869e7431302c4b80923ad0d0f38f4e21\\`. Relatórios locais: `ov10-bridge-report.json` e `ov10-adapter-summary.json`.
- O adaptador terminou com código 1 **porque houve recusas**, não porque a extração ou a codificação das 120 linhas tenha falhado. O código de saída do adaptador retorna 1 quando `refused_rows` é maior que zero, mesmo depois de gravar o CSV candidato e o relatório. O resultado precisa continuar em `REVIEW_REQUIRED`.
- As contagens 295/416 do mapa estático representam entradas de endereço/chave provadas no inventário; não significam que 295 linhas do dump local foram encontradas. Nesta execução, a interseção efetiva com o dump foi de 128 linhas, todas resolvidas pelo bridge.

#### Próxima tarefa exata

1. Ler no arquivo local `ov10-adapter-summary.json` os oito itens de `refused`, usando somente `source_id`, `key` e `reason`; não compartilhar texto-fonte/traduzido, CSV, dump ou JSON integral.
2. Confirmar quais recusas são linhas bloqueadas e quais são exclusivamente ocultas. As bloqueadas continuam proibidas para importação. Nenhuma linha `hide` deve ser liberada em lote; só reconsiderar uma linha oculta após evidência individual de que aparece no jogo.
3. Depois de resolver/documentar todas as oito recusas sem ignorar warnings ou travas, preparar uma nova revisão do candidato. Só então considerar `zmod diff` e `zmod check` numa árvore temporária isolada com a tabela-base correspondente. Ainda não criar ZPK, instalar pack ou pedir teste de gameplay.
4. Não retraduzir nem inventar conteúdo: trabalhar somente com as entradas PT-BR já presentes no dump local.

#### Limites e segurança

- A execução relatada não alterou ISO, packs ativos, checkout, dump ou rascunhos anteriores. Não executou `zmod diff/check`, empacotamento ZPK, instalação ou gameplay.
- A investigação de áudio/SED permanece estacionada. Esta etapa trata exclusivamente da cobertura de texto OV10 do Episode I.
- No início desta revisão local, `work/ptbr-compat` estava 468 commits à frente e 0 atrás de `main`, com merge base inalterado. Os commits desta atualização são apenas documentais e permanecem na branch de trabalho. Nenhuma operação de merge/rebase/force-push ou alteração de base.

### 27/12/2026 — Revisão individual das oito recusas OV10

#### Cinco recusas bloqueadas: mantidas fora do import

- `card_play_sound1_card_play_d_mess_txt03` (`ovl:OV10.OVL:a423a0`): o inventário marca a entrada como nome de arquivo carregado pelo jogo; é identificador de recurso, não texto de interface.
- `card_disp_title4_02_txt` (`a480c0`) e `card_disp_title4_03_txt` (`a480d0`): marcadas como identificadores, não texto. Permanecem bloqueadas.
- `em_mess990_txt` (`a49818`) e `em_mess991_txt` (`a49828`): marcadas como dados binários que apenas se parecem com strings. Permanecem bloqueadas.
- Nenhuma dessas cinco entradas deve ser liberada por `--include-hidden` ou por alteração de metadata.

#### Três entradas ocultas: revisão estática de uso

1. `card_disp_title3_12_txt` (`ovl:OV10.OVL:a48088`):
   - Em `games/x1/src/ov10/card_disp.c`, `Title3_12_txt` faz parte de `x1_CardTitleTxtLst[59]` e de `x1_CardSkipTitleTxtLst[52]` (linhas 1660–1679).
   - O tópico selecionado é desenhado por `x1_CardDispTxtSub(..., x1_CardTitleTxtLst[work->helpTopic], ...)` (linha 1169) e a lista de tópicos usa `x1_CardStrListDisp` (linhas 1097 e 1125).
   - O valor-base correspondente em `games/x1/text/ov10.en.txt` é a sigla curta `HP`. É um rótulo válido e não requer tradução PT-BR; manter fora do candidato automático é correto, mesmo sendo visível.

2. `cgp_ol_mess0000_txt` (`ovl:OV10.OVL:a48cf0`):
   - Em `games/x1/src/ov10/cgp.c`, `OLMess0000Txt` ocupa as posições 6 e 13 de `x1_OLMessTbl[16]` (linhas 782–784).
   - `x1_CGPNextTurnSub` configura a mensagem base de cada fase com `x1_CGPSetMessage(work, work->command.phase)` (linhas 3044–3068); `x1_CardPlayDispInfo` usa `work->mess` como texto do painel (linhas 1191–1219). Portanto a posição participa do caminho de exibição, mas o valor-base do port são quatro espaços de largura completa, não uma frase.
   - Manter oculto/não importado é correto; não há tradução de conteúdo a aplicar.

3. `card_unowned_row_text` (`ovl:OV10.OVL:a4d508`):
   - Em `games/x1/src/ov10/card_fread.c`, `x1_CardListDisp` verifica `work->ownedCount[cardId]` e, no ramo sem cópia adquirida, desenha `x1_text(X1_TEXT_OV10_CARD_UNOWNED_ROW_TEXT)` por `x1_xglFontPrint` (linhas 2531–2574).
   - Portanto não é um símbolo morto nem apenas metadado interno: pode aparecer na lista de cartas quando o jogador ainda não possui aquela carta.
   - A recusa do dump classifica o conteúdo como texto japonês de desenvolvedor; o valor-base do port também é conteúdo japonês codificado, não uma tradução PT-BR existente. Não importar nem inventar uma tradução nesta etapa. Registrar como uma lacuna visual condicional a revisar separadamente caso o escopo passe a incluir novos textos além dos já traduzidos na ISO.

#### Decisão desta revisão

- As oito recusas foram individualmente classificadas: cinco permanecem bloqueadas; duas são rótulos/espacamento sem conteúdo linguístico a traduzir; uma é uma mensagem japonesa condicionalmente visível sem evidência de tradução PT-BR existente.
- Manter `--include-hidden` e `--allow-warnings` desativados. O candidato permanece com **120 linhas codificadas**, 0 warnings e 0 linhas ocultas incluídas. Não há motivo técnico ou linguístico para forçar as outras oito entradas.
- Próxima etapa permitida: preparar uma árvore de mod temporária somente com as 120 traduções aceitas e executar `zmod diff` e `zmod check` contra a extração-base de 416 linhas. Não criar ZPK, instalar pack nem solicitar gameplay até esses gates passarem.

### 27/12/2026 — Preparado validador isolado de zmod diff/check para OV10

- Confirmada a semântica do Zmod 0.4.2: `diff <edited folder> <mod folder>` lê a árvore editada, grava no mod apenas linhas de tabela cujo campo `text` difere de `original` e cria `mod.toml`; `check <mod>` valida as linhas de texto pelo hook de importação do jogo e reporta erros/conflitos.
- Preparado fora do repositório o script local `run-x1-ov10-validation-v1-20261227.ps1`, SHA-256 `982b80b0b2b588b893775c688d3698f1ad3ebbd9bacde47f6b39bf2753934b47`.
- O utilitário usa somente o workroot OV10 já validado `%TEMP%\\x1-ov10-refresh-869e7431302c4b80923ad0d0f38f4e21\\`; confere o relatório (416 linhas-base, 128 mapeamentos, 120 codificadas, 8 recusadas, 5 bloqueadas, 0 warnings, 0 ocultas incluídas), compara id/context/original da tabela candidata com a base e exige que a árvore candidata contenha somente `text/card-game.csv`.
- Em seguida executa `zmod diff` para uma nova pasta de mod temporária com GUID e `zmod check` nessa pasta. Verifica os IDs/metadata da tabela reduzida e os arquivos gerados. Não chama `zmod pack`, não instala, não altera ISO/packs ativos e não reutiliza/apaga pastas anteriores.
- Os logs nativos completos ficam locais. O `zmod check` imprime o texto da linha quando o hook recusa uma conversão; por isso o script não mostra nem pede para compartilhar stdout/stderr bruto. O resumo expõe apenas códigos de saída e contagens de erros/conflitos.
- Arquivo preparado com BOM UTF-8 e CRLF para Windows PowerShell 5.1; hash e estrutura conferidos estaticamente neste ambiente. **Ainda não foi executado no Windows do usuário**, portanto não declarar diff/check aprovados.
- Próxima tarefa: executar esse helper local uma vez e revisar somente `Gate`, `ZmodDiffExitCode`, `ZmodCheckExitCode`, `ZmodCheckErrors`, `ActiveModConflicts`, `DiffModRows` e caminhos temporários. Se houver erro/conflito, manter `REVIEW_REQUIRED` e não empacotar/instalar.

### 27/12/2026 — Corrigida pré-validação CSV do helper OV10 (v2)

#### Resultado da primeira tentativa

- O usuário executou `run-x1-ov10-validation-v1-20261227.ps1`. A execução parou antes de chamar `zmod diff` ou `zmod check`, ao comparar os metadados da linha CSV 291. Nenhuma pasta de mod foi gerada por essa tentativa.
- O v1 usava `Import-Csv` sem `-Encoding` em Windows PowerShell 5.1, cujo padrão é a página ANSI do sistema. O candidato do adaptador é gravado em UTF-8 com BOM; a tabela exportada pelo Zmod pode ser UTF-8 sem BOM. A leitura implícita de arquivos com marcadores diferentes é uma causa plausível para diferenças falsas em `context`/`original`; o erro não prova que os dados-fonte divergiram.
- Outra fragilidade desnecessária do v1 era pressupor que base e candidato sempre teriam a mesma ordem física de linhas.

#### Correção preparada

- Novo helper exclusivo: `run-x1-ov10-validation-v2-20261227.ps1`, SHA-256 `72e9b19ddc181d88c3918bc4a7cec266852bdeb7770dec4d9452ee248e1af4aa`.
- Todos os CSVs agora são lidos por `Import-Csv -Encoding UTF8), sem depender de BOM ou da página ANSI do Windows.
- A comparação de integridade usa dicionários com comparação ordinal por `id`; verifica conjunto completo/sem duplicatas e compara `context`/`original` pelo mesmo ID, não pela posição.
- Mantém os mesmos gates do adaptador: base 416, bridge 128, codificadas 120, recusadas 8, 5 bloqueadas, 0 warnings e 0 ocultas incluídas. A validação segue limitada a `text/card-game.csv`.
- O diretório de saída agora usa prefixo `validation-v2-` mais GUID; a tentativa cria uma nova árvore isolada sem reutilizar a pasta anterior. Se a pré-validação passar, roda `zmod diff` e depois `zmod check`. Não executa `zmod pack`, instalação nem gameplay.
- O script foi gravado com BOM UTF-8 e CRLF para Windows PowerShell 5.1. A revisão estática confirmou que os três usos de importação de CSV chamam a função UTF-8; nenhum `Import-Csv` direto sem encoding permanece; as operações de pack/instalação/launch não estão presentes. Não há PowerShell Windows disponível neste ambiente para uma execução real.
- Próxima tarefa: usuário executa o v2 localmente e compartilha somente os campos não textuais do resumo. Não interpretar a primeira falha como defeito no CSV ou nas traduções; nenhum gate do Zmod foi executado ainda.

### 27/12/2026 — Segunda tentativa de pré-validação OV10 interrompida; validador v3 preparado

#### Resultado local do v2

- O usuário executou `run-x1-ov10-validation-v2-20261227.ps1`. O script interrompeu a execução ao detectar divergência de `context/original` entre tabela-base e candidata. Não chamou `zmod diff` nem `zmod check`; não criou mod, ZPK ou pack.
- A tentativa demonstra apenas que o PowerShell comparou strings diferentes; não demonstra corrupção ou divergência real dos CSVs. O v2 usava `Import-Csv -Encoding UTF8`, enquanto o adaptador lê e escreve CSV com o módulo `csv` do Python. Para eliminar diferenças entre parsers, o gate foi trocado para o mesmo parser CSV do Python utilizado pelo adaptador.

#### Validador v3 preparado

- Novo arquivo versionado: `run-x1-ov10-validation-v3-20261227.ps1`.
- SHA-256: `40643b09d43cf68028dd95bed113b2febb963ca42098396a04c0df22f77fa3f9`.
- O script incorpora uma pequena auditoria Python local que abre base/candidato como `utf-8-sig`, valida cabeçalho, IDs únicos, conjunto completo de 416 IDs, e compara `context`/`original` pelo ID. Se houver divergência real, expõe somente o ID, o campo, comprimentos e hashes SHA-256; não imprime os valores de texto.
- Antes de qualquer Zmod, verifica o relatório do adaptador com os mesmos gates já aceitos (120 codificadas, 8 recusadas, 5 bloqueadas, 0 warnings, 0 ocultas incluídas) e exige que `candidate-mod` contenha somente `text/card-game.csv`.
- Se a auditoria passar, executa `zmod diff` em uma pasta temporária nova, compara via Python que a tabela reduzida corresponda exatamente às linhas alteradas do candidato e verifica que o mod contém somente `mod.toml` e `text/card-game.csv`; então executa `zmod check`.
- Não cria ZPK, não instala, não altera ISO, packs ativos, dump ou candidato anterior. Logs brutos permanecem locais e não devem ser compartilhados.
- O código Python incorporado foi compilado e testado localmente com CSVs sintéticos de 416 linhas, sendo um UTF-8 sem BOM e outro UTF-8 com BOM; a auditoria passou com 120 linhas alteradas. A verificação de diff sintética também passou com as 120 linhas esperadas. Isto valida somente o parser/auditor, não é execução em Windows nem resultado do Zmod real.
- Próxima tarefa: executar o v3 localmente. Se o Python indicar divergência, enviar somente `FIRST_METADATA_MISMATCH_ID`, `FIRST_METADATA_MISMATCH_FIELD` e os hashes (sem valores dos campos). Se passar, enviar os campos resumidos do diff/check. Não empacotar ou instalar independentemente do resultado.

### 27/12/2026 — OV10 candidato aprovado por zmod diff/check; pacote local de teste preparado

#### Resultado local confirmado pelo usuário

- O helper `run-x1-ov10-validation-v3-20261227.ps1` passou por todas as auditorias:
  - Base e candidato: 416/416 linhas.
  - IDs ausentes/extras: 0.
  - Divergência de metadata `context/original`: 0.
  - Linhas alteradas: 120.
  - O `zmod diff` gerou exatamente 120 linhas; 0 IDs ausentes, 0 divergências contra candidato, 0 linhas inalteradas, 0 alterações omitidas e 0 IDs inesperados.
  - `zmod diff` exit 0; `zmod check` exit 0; 0 erros; 0 conflitos com mods ativos.
  - O único conteúdo da pasta do mod é `mod.toml` e `text/card-game.csv`.
- Resultado do usuário: `Gate=PASS`, `BaseRows=416`, `CandidateRows=416`, `AdapterEncodedRows=120`, `DiffModRows=120`, `ZmodCheckErrors=0`, `ActiveModConflicts=0`.
- O v3 parou depois do `zmod check`; não criou ZPK, não instalou, não alterou packs ativos/ISO e não executou gameplay. O mod validado está em `%TEMP%\\x1-ov10-refresh-869e7431302c4b80923ad0d0f38f4e21\\validation-v3-e5ea29e9fb0548c68fe07b1fbb85133e\\ov10-review-mod\\`.

#### Próxima etapa — ZPK local de teste, ainda sem instalar

- Preparado `run-x1-ov10-pack-audit-v1-20261227.ps1`, SHA-256 `1799ff956a93a8717c41ec413aa1e03eac424d3edc3450ecf303a413bda717bd`.
- O script revalida a tabela de base/candidato/diff (416/416/120, IDs e metadata, 120 IDs efetivamente alterados), exige somente `mod.toml` + `text/card-game.csv`, reexecuta `zmod check` na pasta do mod, chama `zmod pack` para um novo destino TEMP com GUID e então executa `zmod check` no próprio ZPK.
- O gate do pacote exige um único arquivo de conteúdo, exatamente uma tabela de texto e zero outros tipos de arquivo, zero erros e zero conflitos. O script informa tamanho, SHA-256 e caminho TEMP do pacote. Logs brutos permanecem locais.
- Não instala, não ativa, não altera a pasta de mods, packs ativos ou ISO, e não executa gameplay. Não sobrescreve artefato existente.
- O Python embutido foi compilado e testado localmente em CSVs sintéticos UTF-8 com 416 linhas e 120 alterações; também foi validado o parser da saída de contagem do Zmod. Script gravado com BOM UTF-8 e CRLF. Não foi executado no Windows do usuário e não há resultado de pacote a declarar ainda.
- Próxima tarefa: executar o helper local. Compartilhar apenas `Gate`, exit codes, contagens de arquivos/tabelas, erros/conflitos, tamanho e SHA-256. Depois do PASS, decidir separadamente sobre instalação/teste de gameplay; não instalar automaticamente.

#### Estado de escopo

- A cobertura automática aceita para OV10 é de 120 linhas; oito recusas foram revisadas individualmente e mantidas fora (cinco bloqueadas, duas sem conteúdo linguístico a traduzir e uma lacuna japonesa condicionalmente visível sem tradução PT-BR já comprovada).
- Investigação de áudio/SED segue estacionada. Nenhum conteúdo protegido foi enviado ao repositório. Não há merge/rebase/force-push nem alteração de base.

### 27/12/2026 — Correção da ordem de trabalho: comparação integral entre ISO original e traduzida antes de continuar os mods de tabela

#### Pedido do usuário e esclarecimento do estado

- O usuário apontou corretamente que a sequência recente de OV10 estava validando somente uma tabela de 416 linhas, enquanto o objetivo principal é recuperar todas as alterações PT-BR já existentes na ISO traduzida e fazer o port aceitá-las. O ZPK OV10 de teste não é o mod final e não cobre a tradução do disco.
- O ZPK local de teste OV10 foi criado e validado com sucesso: 13.830 bytes, SHA-256 `de4be58d7a5b123238141193694c4ab793ac3d7d5db40935678574e528afdbce` (sem espaço; hash completo deve ser lido do console do usuário), um único arquivo/tabela de texto, `zmod check` exit 0, zero erros e zero conflitos. Permanece somente em TEMP; não foi instalado nem ativado. Este é apenas um teste isolado da via de importação OV10.
- A ordem de trabalho descrita nos blocos B–F continua sendo a referência; para não confundir uma validação de tabela com o objetivo global, retomar o fluxo de inventário/delta integral antes de novas tabelas ou novos ZPKs isolados.

#### Ferramenta existente para a etapa que o usuário está pedindo

- O fork já contém `tools/translation/x1_iso_pair_audit.py` (blob `d6e194526332e6a3bd086eee7c3c5c29f85c272b`) e `tools/translation/test_x1_iso_pair_audit.py` (blob `b2b886b75ae1505dda445ff5299e9e9ea3cb6504`).
- A ferramenta recebe `--original-iso`, `--translated-iso`, `--extractor-root`, `--out` e opcionalmente `--csv-out`. Abre ambas as ISOs somente para leitura, exige boot/edição compatível e as três chains 0/1/2, percorre todas as entradas das três TOCs e os arquivos ISO9660 fora das chains.
- A comparação é por caminho lógico e conteúdo recebido pelo runtime: os recursos ARX válidos são expandidos conforme a regra do jogo; recursos marcados como packed mas sem cabeçalho ARX válido são comparados como bytes crus. O relatório distingue `logical_identical`, `logical_different`, `only_original`, `only_translated` e `read_error`, além de alterações físicas de layout e armazenamento (`layout_changed`, `storage_changed`).
- O relatório JSON/CSV contém caminhos, tamanhos, hashes, localização física e estados; não contém strings, bytes de recursos, imagens ou áudio. O código não altera as imagens de disco.
- Os testes existentes cobrem a classificação sintética de recursos idênticos após relocação/recompressão, recursos diferentes, ausentes e erro de leitura. A ferramenta **não tem execução real das duas ISOs registrada neste handoff**; não afirmar que a comparação integral já foi feita.
- Limite importante: o auditor prova diferenças de recursos, mas não decide quais diferenças são tradução, correção, repack, alteração de TOC ou conteúdo não textual, e não altera o Zohar para aceitar nada. Essas etapas exigem triagem por formato e comparação com os packs/recursos que o port realmente carrega.

#### O que já foi feito — comparações distintas, não substitutas da ISO-pair audit

- Inventário metadata-only de uma ISO PT-BR: 9.188 entradas em três chains; 5.185 cobertas por pelo menos um manifesto seletivo e 4.003 fora desses manifestos. O inventário não lê payloads.
- Comparação de identidade da ISO PT-BR contra a extração raw do Zohar: 929/929 recursos selecionados de dados/texto/cenas idênticos; 236/236 recursos selecionados de mídia idênticos; auditorias visuais seletivas também foram executadas em escopos limitados. Esses resultados respondem se os recursos selecionados da ISO chegam intactos ao pack convertido, não quais recursos a tradução mudou em relação ao disco-base.
- OV10: uma tabela isolada de 416 linhas, 120 alterações codificadas e validadas por `zmod diff`, `zmod check` e ZPK de teste. Não equivale à extração ou ao merge de todas as alterações do disco.

#### Sequência global retomada

1. Identificar inequivocamente a ISO USA limpa usada como base e a ISO PT-BR resultante do patch/tradução. Não assumir que o mesmo nome de arquivo prove qual papel ela ocupa ou que o patch foi aplicado sobre a revisão correta.
2. Executar `x1_iso_pair_audit.py` nas duas imagens read-only e recolher as contagens completas de `logical_identical`, `logical_different`, `only_original`, `only_translated`, `read_error`, `layout_changed` e `storage_changed`. Manter JSON/CSV locais e compartilhar somente contagens agregadas e estados necessários.
3. Cruzar o conjunto inteiro de caminhos alterados/exclusivos com o inventário de 9.188 recursos e os manifestos por família: boot ELF/overlays e tabelas do programa; tabelas binárias; EVT/UML e diálogos; fontes/glyphs; imagens/texturas/modelos; filmes/mídia; formatos restantes. Separar mudança lógica de simples relocação/recompressão.
4. Para cada recurso logicamente diferente, verificar se a diferença é texto PT-BR, imagem/texture de tradução, dado binário traduzido, asset não linguístico, conteúdo removido/novo ou erro de leitura. Comparar então com `main.zpk`, `render.zpk`, tabelas do projeto e capacidades de importação/exportação do Zohar.
5. Classificar cada diferença como preservada automaticamente, integrada por recurso/mod, ainda sem suporte no port, ou não relacionada à tradução. Só desenvolver conversores/hooks para diferenças comprovadas que o port não aceita. Não importar todas as diferenças cegamente.
6. Consolidar as alterações elegíveis num único mod de integração, com `zmod diff/check`, auditoria de conteúdo do pacote e validação de runtime; evitar criar novos ZPKs de uma tabela por vez antes de entender o delta global.

#### Caminhos locais e pré-condição ainda pendente

- ISO traduzida PT-BR (confirmada pelo usuário em 27/12/2026): `C:\\Users\\Yago\\Desktop\\Demais pastas\\xdelta\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`. É a imagem resultante da tradução PO.B.R.E./TransXeno.
- ISO original USA (confirmada pelo usuário em 27/12/2026): `D:\\Downloads\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`. Usar como ponta `original` do comparador; será aberta somente para leitura.
- Os papéis foram explicitamente fornecidos pelo usuário. Não perguntar novamente enquanto os arquivos existirem; validar cada caminho por `Test-Path -LiteralPath`. Não copiar, renomear, sobrescrever ou modificar as imagens.
- Extractor local conhecido: `C:\\Users\\Yago\\Xenosaga1PythonExtractor`. Saídas JSON/CSV do pair audit devem ficar numa pasta nova sob `D:\\Zohar-MediaAudit`, nunca no checkout.
- Nenhuma ISO foi alterada, nenhum arquivo protegido foi enviado ao GitHub e nenhum pack ativo foi modificado nesta retomada.

### 27/12/2026 — par de ISOs confirmado; comparador integral preparado para execução local

#### Par de entrada

- ISO original USA: `D:\\Downloads\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`.
- ISO traduzida PT-BR: `C:\\Users\\Yago\\Desktop\\Demais pastas\\xdelta\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`.
- Papéis de cada imagem confirmados diretamente pelo usuário nesta data. O wrapper usa a primeira em `--original-iso` e a segunda em `--translated-iso`.
- Extractor local: `C:\\Users\\Yago\\Xenosaga1PythonExtractor`. Python 3.12.10 (64-bit) já havia sido detectado em execução anterior.

#### Script entregue

- Arquivo: `run-x1-iso-pair-audit-v1-20261227.ps1`.
- SHA-256: `67ed65aa499a25ad6b342cd4f212710fda62b1e0fda5832b9ae77ad7b9482167`.
- O helper baixa duas ferramentas da revisão pinada `4106ac8312c5fa28d230c3bddf0922fdba171c9d` e verifica o Git blob SHA-1 antes de executar:
  - `tools/translation/x1_iso_pair_audit.py`: `d6e194526332e6a3bd086eee7c3c5c29f85c272b`.
  - `tools/translation/x1_resource_identity_audit.py`: `77b02979906c70f76adffd5987faf3fcbc7b9318`.
- Confere a existência das duas ISOs e dos módulos `iso9660.py`, `chains.py`, `toc.py`, `arx.py`; verifica Python 3.9+ e executa `py_compile` nos helpers antes de ler as imagens.
- O comparador examina todas as três chains/TOCs e os arquivos ISO9660 fora delas. Compara o payload lógico recebido pelo runtime; expande ARX apenas quando a assinatura/flags correspondem ao comportamento confirmado do jogo. Separa diferenças de conteúdo de mudanças de layout e armazenamento.
- JSON/CSV e logs são escritos numa pasta nova `D:\\Zohar-MediaAudit\\x1-iso-pair-audit-v1-20261227-<GUID>\\`. O relatório contém caminhos lógicos, tamanhos, hashes, layout e status, mas não conteúdo de texto, imagem, áudio ou bytes dos recursos. O wrapper exibe somente contagens e mantém stdout/stderr detalhados locais.
- Não extrai recursos para pastas de jogo, não executa Zmod, não cria ZPK, não instala e não altera ISO, packs, checkout ou runtime.
- Script está em UTF-8 com BOM e CRLF. Hash e estrutura foram conferidos; esta sessão não dispõe de Windows PowerShell para executar o wrapper. A comparação real ainda depende da execução local.
- Próximo passo: usuário executa uma vez e compartilha apenas `LogicalPaths`, contagens por status, `LayoutChanged`, `StorageChanged`, contagens de recursos por lado, duplicatas e `ReadErrors`. Não enviar JSON, CSV ou logs. Depois, cruzar as diferenças por formato/família com o inventário global e decidir quais mudanças representam tradução e quais o Zohar ainda não preserva.




### 27/12/2026 — Primeira comparação real das duas ISOs concluída; triagem por extensão preparada

#### Resultado confirmado pelo usuário

- O usuário executou localmente `run-x1-iso-pair-audit-v1-20261227.ps1` com os caminhos previamente confirmados.
- O comparador percorreu **9.208 caminhos lógicos**: 7.770 `logical_identical`, 1.438 `logical_different`, 0 `only_original`, 0 `only_translated` e 0 `read_error`.
- Inventário: 9.188 recursos de archive em cada ISO e 20 arquivos ISO9660 em cada ISO. Duplicatas: 0 em ambos os lados. Erros de leitura: 0.
- `layout_changed=9.175`: número de caminhos existentes nos dois lados cuja localização física mudou (chain, sector ou LBA). Isso não significa que 9.175 conteúdos foram traduzidos ou alterados logicamente.
- `storage_changed=1.438`: número de pares com alteração de bytes/tamanho armazenado ou estado de compressão. Neste resultado, coincide com a quantidade de diferenças lógicas, mas a classificação independente deve continuar preservada.
- Os tamanhos das ISOs informados pelo usuário foram 8.468.299.776 bytes (original) e 8.470.298.624 bytes (traduzida). A diferença total de tamanho não classifica por si só o conteúdo modificado.
- A igualdade de conjunto de caminhos (nenhum exclusivo) e a ausência de erros/duplicatas indicam que a comparação lógica integral foi concluída com dados consistentes. Isto ainda não classifica as 1.438 diferenças como tradução: podem incluir texto, recursos visuais, dados, repacking ou outras alterações do patch.

#### Observação sobre o Gate do wrapper v1

- O console mostrou `AuditExitCode` vazio e `GATE: REVIEW_REQUIRED`, apesar de ambos os relatórios terem sido gerados e de o resumo conter 0 erros de leitura e 0 duplicatas.
- Na implementação pinada do auditor, `main()` retorna 1 somente quando há erros de leitura ou duplicatas; retorna 0 quando ambos são zero. Assim, os dados do relatório apontam para código de saída esperado 0. O valor em branco é uma falha de captura/exibição do wrapper PowerShell, não evidência de falha no comparador.
- Não repetir a leitura das ISOs apenas por causa desse campo. O JSON/CSV existente deve ser validado localmente a partir das próprias linhas e do resumo; não solicitar ao usuário que envie esses arquivos ou logs.

#### Próxima etapa — triagem local, sem expor caminhos ou conteúdo

- Preparado fora do checkout o helper `summarize-x1-iso-pair-v1-20261227.ps1`, SHA-256 `0ba17be695ddaab1f1bb70b33dc661c71aa695a6ff7f627356ed456b0c0d6687`.
- O script lê apenas o JSON produzido pela auditoria já concluída, verifica schema e consistência das contagens do resumo contra as linhas de `resources`, recalcula o Gate pelo conteúdo do relatório e agrega as 1.438 diferenças por extensão e par de chain.
- Exibe apenas contagens agregadas; não imprime caminhos, nomes de arquivos, hashes, strings, conteúdo ou bytes dos recursos. Não lê novamente as ISOs, não extrai dados, não altera o JSON/CSV de origem, checkout, packs ou jogo.
- Caminho padrão do relatório está preenchido com o JSON desta execução. Se necessário, pode ser informado por parâmetro.
- Próximo passo: executar o helper uma vez e compartilhar somente as contagens revalidadas, Gate e tabelas agregadas por extensão/cadeia. Com essa classificação inicial, cruzar as famílias alteradas com os manifestos e formatos do Zohar antes de construir novos adapters/mods.


### 27/12/2026 — Delta ISO revalidado e triagem por extensão/cadeia concluída

#### Resultado local informado pelo usuário

- O usuário executou `summarize-x1-iso-pair-v1-20261227.ps1` sobre o JSON já gerado, sem reabrir as ISOs.
- Gate: `COMPLETE_REPORT_VALID`. O resumo corresponde às 9.208 linhas de `resources`; `SummaryMatchesRows=True`; 7.770 `logical_identical`; 1.438 `logical_different`; 0 exclusivos; 0 erros; 0 duplicatas.
- `ExpectedPythonExitCode=0` foi inferido da regra de retorno do auditor e do resumo validado; não é uma leitura retroativa do handle do processo PowerShell. Isso explica o campo vazio do wrapper v1 sem invalidar o relatório.
- Extensões com diferenças: .evt 491; .uml 319; .bin 256; .vds 119; .a 98; .pss 91; .txt 18; .vdm 11; .swd 8; .jpg 7; .xtx 7; .ovl 5; .lst 2; .sed 2; .69 1; .dat 1; .ipu 1; .res 1. Total: 1.438.
- Distribuição por cadeia: 0→0 = 1.032; 1→1 = 214; 2→2 = 186; ISO9660 = 6.
- As maiores famílias são .evt e .uml (810 diferenças combinadas), seguidas por .bin (256), .vds (119), .a (98) e .pss (91). Extensão não é prova de conteúdo traduzido; ainda é necessário cruzar caminhos com os manifestos e os formatos reais.
- Nenhum conteúdo/caminho individual foi exibido ou enviado.

#### Gates de preservação existentes que devem ser reutilizados, não repetidos

- Auditoria de identidade texto/dados/cenas: 929/929 recursos selecionados byte-idênticos entre ISO PT-BR e extração raw do Zohar; inclui os padrões `data/umn/*.uml`, `data/umn/event*.txt`, `data/scene/*.evt`, `data/system.evt`, `data/base.evt` (opcional) e 17 fontes fixas de tabelas/dados.
- Auditoria de identidade visual selecionada: `ALL_SELECTED_VISUAL_SOURCES_BYTE_IDENTICAL` para o manifesto visual (inclui texturas, fontes, modelos, efeitos, JPEGs, páginas UML, arquivos `data/scene/*.a` e containers visuais específicos). Isso é prova de preservação apenas para o manifesto selecionado, não para todos os assets do disco.
- Auditoria de identidade de mídia: 236/236 recursos selecionados byte-idênticos, resultado `ALL_SELECTED_MEDIA_SOURCES_BYTE_IDENTICAL`; escopo PSS/IPU e CAP quando presente.
- Assim, diferenças no par ISO dentro desses manifestos não são automaticamente candidatos a ZPK: a comparação anterior já mostrou que as fontes traduzidas selecionadas chegam intactas à extração Zohar. A cobertura dos manifestos pode se sobrepor; não somar totais por escopo para obter a união.
- A trilha de áudio/SED continua estacionada; não investigar nem classificar .sed/.swd nesta etapa.

#### Próxima etapa — cruzar as 1.438 diferenças com os manifestos que já passaram

- Preparado helper local `crosswalk-x1-iso-delta-v1-20261227.py`, SHA-256 `95fa0316f9d14bd1496495f352e85ac6877b56f42c32517a084da067482cb77a`.
- Lê somente o JSON `iso-pair-report.json`; não abre ISO, extração, pack ou checkout.
- Baixa do commit imutável `4106ac8312c5fa28d230c3bddf0922fdba171c9d` o manifesto `tools/translation/x1_resource_identity_audit.py`, verifica seu Git blob SHA-1 `77b02979906c70f76adffd5987faf3fcbc7b9318` e reutiliza exatamente as regras de seleção de dados/texto/cenas, visual e mídia já usadas pelo projeto.
- Executa teste interno dos padrões de caminho e valida novamente schema, contagens de status, contagens de layout/armazenamento, zero erros, zero duplicatas e ausência de caminhos exclusivos.
- Imprime somente contagens por extensão, cadeia e combinação de escopos: diferentes dentro do manifesto de dados/texto, visual, mídia, união de qualquer escopo e fora de todos. Nenhum caminho, nome de arquivo, hash ou conteúdo de recurso é impresso.
- O script não analisa SED/SWD, não extrai recursos e não cria/instala ZPK.
- Próximo passo: executar uma vez e compartilhar apenas tabelas agregadas. Priorizar então os recursos diferentes que estejam fora de todos os manifestos anteriores, sobretudo .bin não selecionados, .vds/.vdm e texto/dados ainda sem cobertura; não voltar a trabalhar nos EVT/UML/PSS que já tenham prova de preservação.


#### Verificação estática do helper de cruzamento

- `crosswalk-x1-iso-delta-v1-20261227.py` passou em `py_compile`.
- O teste sintético local validou a contagem da união sem dupla contagem, interseções data+visual, seleção por extensão e cadeia, caminhos fora dos manifestos e validação de consistência do relatório.
- O teste foi feito com relatório e matcher sintéticos: ele valida o código do agregador, não representa uma execução sobre o JSON real do usuário.
- A execução real deste helper permanece pendente; o único próximo input necessário é a saída agregada por escopo/extensão/cadeia.


### 27/12/2026 — Cruzamento real do delta com os manifestos de preservação aprovado

#### Resultado local informado pelo usuário

- O usuário reexecutou o resumo-base (mantendo COMPLETE_REPORT_VALID) e executou crosswalk-x1-iso-delta-v1-20261227.py.
- CrosswalkGate=PASS; relatório-base consistente; 9.208 caminhos, 7.770 idênticos, 1.438 diferentes, zero exclusivos, zero erros; manifesto pinado verificado por Git blob SHA-1 77b02979906c70f76adffd5987faf3fcbc7b9318; self-test do manifesto passou.
- Escopos dos recursos logicamente diferentes (não somar diretamente porque há interseção): DataText 835; Visual 431; Media 92; união de ao menos um manifesto 1.039; fora de todos os manifestos 399.
- Interseções disjuntas informadas: somente data 516; data+visual 319; somente visual 112; somente media 92; fora de todos 399. Total 1.438. A interseção de 319 é principalmente as páginas UML selecionadas nos dois gates.
- Por extensão fora de todos os manifestos: .bin 253; .vds 119; .vdm 11; .swd 8; .ovl 5; .sed 2; .69 1. Total 399. As seis entradas ISO9660 estão incluídas no total fora de todos e também aparecem no cruzamento por cadeia; não somar novamente.
- Distribuição por cadeia das 1.438 diferenças: chain 0→0 = 1.032; chain 1→1 = 214; chain 2→2 = 186; ISO9660 = 6.
- Fora dos manifestos por cadeia: chain 0→0 = 263; chain 1→1 = 87; chain 2→2 = 43; ISO9660 = 6. Total 399.
- Interpretação: os 1.039 recursos selecionados já estão cobertos por gates de preservação ISO traduzida → extração Zohar. Não concluir que estão traduzidos ou visualmente corretos apenas por isso; apenas que o conversor preserva byte a byte as fontes selecionadas. O alvo de nova investigação passa a ser os 399 fora de todos os manifestos.

#### Prioridade e suspensão de áudio

- O manifesto de mídia aprovado cobre PSS/IPU/CAP, não VDS/VDM/SWD/SED. O usuário tem prioridade em tradução, não em reiniciar a trilha de áudio.
- .vds (119), .vdm (11), .swd (8) e .sed (2) ficam estacionados para qualquer futura investigação de voz/áudio. Não ler payloads nem desenvolver parser/decoder para essas extensões agora.
- Famílias ativas para triagem seguinte: .bin fora do manifesto (253 diferenças por extensão no relatório, incluindo possíveis arquivos ISO9660, a separar por kind), .ovl (5), .69 (1) e os seis arquivos ISO9660 (sem somar estes seis duas vezes aos 399). Não presumir que uma extensão prove conteúdo textual.

#### Próxima ferramenta local

- Preparado triage-x1-uncovered-nonaudio-v1-20261227.py, SHA-256 e33182d175c12e4aaa81046575d716ce6cfba646747381b9433bf212a618f8e7.
- Lê somente o iso-pair-report.json já existente e descarrega a revisão pinada do manifesto de identidade para verificar se cada diferença realmente ficou fora de todos os três escopos. Não reabre ISOs nem lê packs, extrações ou payloads.
- Revalida schema, contagens das linhas/status, layout/storage, erros, duplicatas e caminhos exclusivos.
- Separa recursos de archive dos arquivos ISO9660; classifica .vds/.vdm/.swd/.sed apenas por extensão e contagem, sem inspeção, deixando-os estacionados.
- Agrupa as diferenças ativas .bin, .ovl e .69 por extensão, cadeia e diretório-pai de dois componentes. Mostra apenas diretórios agregados, não nomes de arquivos/caminhos completos; recursos ISO9660 são apresentados apenas por extensão/contagem.
- Testes sintéticos do agregador e do gate passaram; py_compile passou. O self-test é sintético e não baixa o manifesto remoto; a execução real baixa e verifica o Git blob fixado.
- Próximo passo: o usuário executa o helper uma vez e compartilha apenas as tabelas agregadas. Usar os grupos por diretório para selecionar o próximo formato conhecido e compará-lo com tabelas/containers/runtime do Zohar antes de qualquer importação ou ZPK. Nenhum trabalho em voz/áudio é autorizado por essa triagem.


### 27/12/2026 — Retomada do port Episodes I–III e revisão upstream 0.4.3

#### Conferência do repositório e da origem

- Trabalho feito exclusivamente no fork mYagoSec/project-zohar-ptbr, branch work/ptbr-compat. A branch continua baseada em main (merge-base edad942ec37448c0740d9e282a8aaea24f88583e); na última comparação estava 488 commits à frente e 0 atrás. Nenhuma alteração foi feita em main, no repositório original, em releases ou no catálogo público RecompLauncher.
- O upstream foi conferido até main 335aba1a763e7dd310a0a32f0df72de72d7f7fdf. A release/tag mais recente é 0.4.3, commit f8e8c02472da5eb6b4abe4760f24a410da150d97, publicada em 25/12/2026.
- A maior parte das mudanças gerais de 0.4.3 (aspecto das cutscenes, renderer e shader) já estava no fork por correspondência de Git blob. O commit upstream 86cafef3273c5b1a5d5893cb112c345bb9491df3 (matriz de junta do actor X1) também já estava incorporado.
- Foi portado o commit upstream 28438d8c6c5e4eb69b954345a12c6db7af0b6704, que permite ler arquivos de archive anexados além dos segmentos ISO 9660 declarados, por LBA relativo ao primeiro segmento, somente se a faixa permanecer dentro da imagem e as condições de continuidade permitirem leitura segura. O novo player Flash do commit upstream 335aba1... foi revisado e não portado por ser específico de A Missing Year, fora do escopo dos três episódios.

#### Resultado local informado para o delta X1

- A execução do usuário do helper antigo triage-x1-uncovered-nonaudio-v1-20261227.py confirmou UncoveredTriageGate=PASS, SourceReportConsistency=PASS, LogicalPaths=9208, LogicalDifferent=1438, OutsideAllExistingManifests=399 e RESOURCE_PAYLOADS_READ=0.
- A saída separou 393 recursos de archive e 6 arquivos ISO9660. Os 140 recursos .vds/.vdm/.swd/.sed foram apenas contados e continuam estacionados; nenhum payload de áudio/voz foi lido.
- O agrupamento inicial dos 253 arquivos .bin em data/yamamoto/ não representa 253 recursos não-áudio. A documentação/código confirma data/yamamoto/snd/sed/*.bin como containers de som de batalha. O único caminho .bin de modelo/arma explicitamente reconhecido pelo conversor é data/yamamoto/wpn/mmo_rd15.bin. Outros .bin permanecem não classificados até revisão específica; não generalizar a classificação para a pasta wpn inteira.
- Os 5 .ovl e 1 .69 são entradas ISO9660 e não recursos de archive; não somar novamente ao total de 399.

#### Ferramenta refinada versionada

- Foram adicionados tools/translation/x1_uncovered_path_triage.py e tools/translation/test_x1_uncovered_path_triage.py, com etapa própria no workflow CI.
- O helper lê somente o iso-pair-report.json já existente e o manifesto pinado no commit 4106ac8312c5fa28d230c3bddf0922fdba171c9d, conferindo Git blob SHA-1 77b02979906c70f76adffd5987faf3fcbc7b9318. Não abre ISOs, packs ou payloads. Agrupa por diretório/categoria sem exibir caminho individual, hash, string de jogo ou bytes.
- A classificação reserva known_weapon_model_container somente para data/yamamoto/wpn/mmo_rd15.bin; snd/sed continua estacionado e os demais .bin ficam unclassified_yamamoto_bin.
- O helper refinado ainda NÃO foi executado pelo usuário sobre o relatório real. A saída anteriormente fornecida refere-se ao helper antigo e não pode ser apresentada como resultado do novo.

#### Alterações no fork

1. Commit 0e2464ac55cd367377c0dd189d28779431b86c19 — fix: read X1 patched archive entries beyond piece extents.
   - Atualiza o ArchiveGroup compartilhado para ler por LBA entradas anexadas além dos segmentos ISO 9660, respeitando o limite da imagem e a continuidade dos segmentos.
   - Adiciona notas de conversão para X1/X2/X3 e testes sintéticos de ISO modificada para X1 e X2.
   - A execução CI descendente d5f5ad898f823728b733390d96b1e7a6c234c779 terminou success no run 52167947282, incluindo essa alteração e os testes de conversão correspondentes.

2. Commit d5f5ad898f823728b733390d96b1e7a6c234c779 — tools: refine uncovered Yamamoto resource path triage.
   - Versiona o novo helper e inclui seu teste no workflow.

3. Commit 9d983af2eec299d2b5ef886ee5c272873459fbdf — fix: port Xenosaga II and III compatibility updates.
   - Adiciona guards para chaves de registros de mapa inexistentes nos natives/runtime do Episode II, incluindo o puzzle dos blocos de Omega; adiciona test_x2_objx e defeito B3 a games/x2/ORIGINAL_DEFECTS.txt.
   - Corrige scissor persistente entre frames no Episode II e adiciona regressão test_x2_render.
   - Corrige sombras de atores filhos anexados nos Episodes II e III; filhos usam esfera world-space do packet raiz no culling. Evita que MOBJ/cockpits do Episode II virem casters 3D devido ao shadow type drop-circle.
   - Adiciona geração de modelos para invalidar um cache limitado de contagens de break-up no Episode II.
   - Porta correções do som do Episode II: reinício de efeitos ADPCM em loop para evitar empilhamento; libertação de one-shot sobre sample em loop via ENDX ou note-off; dispatch do CC 99 para não manter NRPN/FX1 armado através dos marcadores de loop. Mantém polifonia musical separada da regra de reinício de efeitos. Atualiza docs/x2/sound.md e tests/test_x2_sound.c.
   - O filtro de testes do workflow inclui test_x2_sound, test_x2_objx e test_x2_render.

4. Commit a64737387cc1a3c25fd4cf95c8b5f496349bd6ab — test: align Yamamoto triage fixtures with exact resource paths.
   - Alinha fixture com mmo_rd15.bin e inclui outro .bin em wpn como não classificado.
5. Commit 28e7cf17f27a4148cc0573a441b331bf32f5415e — test: aggregate uncovered path categories across directories.
   - Corrige o teste para somar a mesma categoria em diretórios diferentes, sem sobrescrever contagens.
6. Commit 8ed513d554dfdc341a6f7bdbc03bdd3da21fdf46 — test: remove duplicate X2 sound regression case.
   - Remove uma duplicação do caso test_effect_restart_and_one_shot_loop, que já existia no teste e havia sido inserido novamente durante o porte. A revisão estática posterior não encontrou nomes de teste duplicados em tests/test_x2_sound.c.

#### GitHub Actions: resultados efetivamente confirmados

- Run 52167947282, revisão d5f5ad8..., concluiu success: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52167947282
- Runs 52169511014 (revisão 9d983af...) e 52169626742 (a647373...) falharam apenas na etapa nova de teste Python do helper, antes da configuração CMake/build. As causas identificadas nos logs foram corrigidas: fixture com caminho antigo e agregação de categorias por diretório sobrescrita.
- Run atual 52169820820, para o SHA 8ed513d554dfdc341a6f7bdbc03bdd3da21fdf46: na última consulta, todos os passos Python de tradução/auditoria (incluindo o refinamento Yamamoto), manifestos, UML e verificações PowerShell estavam success; Install tools (Windows) e Restore movie decoding library também estavam success. A etapa Configure (CMake Windows) continuava in_progress; Build e Test synthetic disc converters ainda pendentes. Nenhuma falha estava registrada. Link: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52169820820
- Portanto, ainda não declarar build Windows nem testes C/C++ aprovados. Reconsultar esse run antes de finalizar o próximo bloco.

#### Estado de testes, conteúdo e limites

- Nenhuma ISO foi reaberta ou alterada nesta retomada; nenhum payload protegido foi incluído no GitHub.
- O teste sintético do leitor de archive foi executado com sucesso na CI 52167947282; a comparação real das duas ISOs não foi repetida.
- O conjunto dos ports X2/X3 está versionado, mas build/test C/C++ ainda aguarda resultado do run 52169820820. Não houve gameplay manual, validação local pelo RecompLauncher, conversão integral das três ISOs ou validação visual/sonora em jogo nesta retomada.
- Nenhum ZPK foi criado/instalado e nenhum pack ativo foi modificado neste bloco.
- A trilha de áudio/voz dos 140 deltas X1 continua estacionada. As mudanças no código de som referem-se a bugs de runtime X2 encontrados no upstream, não à inspeção de payloads X1.

#### Próximas tarefas

1. Consultar o resultado final do Actions 52169820820. Se Configure, Build ou testes falharem, ler o log exato e corrigir sem remover verificações. Se passarem, registrar conclusões/etapas reais.
2. Quando a branch atual estiver sincronizada no Windows do usuário, executar uma vez python tools/translation/x1_uncovered_path_triage.py sobre o iso-pair-report.json já existente e compartilhar somente tabelas agregadas por diretório/categoria/contagem. Não enviar JSON/CSV/logs nem reabrir ISOs.
3. Com essas contagens refinadas, selecionar uma família/caminho ativo confirmado e compará-lo com formatos documentados/conversores/runtime. Manter snd/sed e VDS/VDM/SWD/SED estacionados; não criar ZPK nem instalar mod sem os gates.
4. Atualizar este handoff com o resultado do Actions e o estado local exato antes de trocar de conversa.


### 27/12/2026 — conclusão da CI Windows e descoberta dos dados Think de batalha

#### CI e correção X2

- A CI 52169820820, no commit 8ed513d..., concluiu failure no Windows Build. Os testes Python, inclusive o helper refinado, passaram; a configuração CMake também passou. A compilação parou por um comentário C inválido em games/x2/include/x2_models.h: a linha `# Closes every twin. */` deveria ser comentário `/* ... */`.
- Correção aplicada somente em work/ptbr-compat no commit 62c7718a2b8e3f00f3203390106d90405eb73233 (`fix: correct X2 model header comment`).
- A nova CI 52174298473 concluiu success: testes Python/PowerShell, Configure, Build, Test synthetic disc converters e etapas de arquivo do workflow terminaram com sucesso. Release job foi skipped conforme o workflow. Link: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52174298473.
- A falha de compilação anterior foi isolada a esse comentário e corrigida; não removeram-se warnings, testes ou gates para obter o sucesso.

#### Resultado refinado do usuário e interpretação dos 253 .bin

- O usuário executou tools/translation/x1_uncovered_path_triage.py sobre D:\\Zohar-MediaAudit e confirmou: LogicalPaths=9208, LogicalDifferent=1438, OutsideArchiveResources=393, OutsideISO9660Files=6, OutsideAllExistingManifests=399, YamamotoBinDifferent=253, SourceReportConsistency=PASS, UncoveredPathTriageGate=PASS e RESOURCE_PAYLOADS_READ=0.
- O agrupamento real foi: data/yamamoto/snd/sed/ = 160 .bin; data/yamamoto/think/ = 93 .bin. Os outros deltas de áudio seguem: .sed=2, .swd=8, .vdm=11, .vds=119. Os 5 .ovl + 1 .69 continuam ISO9660, fora dos resources de archive.
- Os 160 de snd/sed são containers de som de batalha conhecidos e continuam estacionados. Nenhum payload de áudio/voz foi lido.
- Os 93 de think não são mais uma categoria genérica desconhecida. A revisão do código X1 confirma que data\\yamamoto\\think\\thinkNNN.bin são dados binários de scripts de batalha por mapa:
  - games/x1/port/x1_think_map.c define o caminho e mapeia números de mapa para arquivos thinkNNN.bin.
  - games/x1/src/main/res_get_path.c carrega o think file como parte dos recursos do mapa; games/x1/src/main/map_1.c entrega os bytes a x1_dataThinkDataSet.
  - games/x1/src/ov01/cmd.c implementa o interpretador Think para programas de inimigos; os dados são blocos de halfwords little-endian com offsets relativos. A tabela de comandos inclui MSG; x1_cmdMsg usa thinkString para ler uma string null-terminated do bloco e envia o texto a x1_battleMsgPut ou x1_battleMsgPut2, que abre a janela de mensagem em batalha.
- Portanto, esses 93 arquivos podem conter texto exibido ao jogador, além da lógica de batalha. Isso não prova que todos os 93 contenham mensagens: payloads ainda não foram examinados, e a quantidade de strings alteradas/PT-BR permanece desconhecida.
- Não confundir esse conjunto com os containers snd/sed nem com os dados de modelo em wpn. O arquivo específico wpn/mmo_rd15.bin é um container de modelo/arma reconhecido pelo conversor, mas não apareceu no grupo real dos 253 da execução.

#### Refinamento de ferramenta e próximo passo técnico

- tools/translation/x1_uncovered_path_triage.py foi atualizado para classificar data/yamamoto/think/*.bin como `known_battle_think_program_data_requires_message_inventory`, mantendo o modo apenas metadados e RESOURCE_PAYLOADS_READ=0. Não extrai caminho individual nem conteúdo.
- tools/translation/test_x1_uncovered_path_triage.py ganhou fixture de think para provar a distinção entre áudio, dados Think, modelo/arma e arquivos ainda sem classificação.
- Commits: de9e7c10e1cd55ee313263f42d1cfb45df59ecf4 (classificação) e 1aac562878cdf2d0c72b053161f8160d78e7757c (fixture).
- A CI acionada pelo segundo commit está queued no run 52177704964: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52177704964. Não declarar esta última alteração aprovada até esse run concluir.
- Próxima tarefa de engenharia: desenhar um inventário local, somente leitura, dos 93 arquivos Think. O leitor deverá respeitar o container/archive e o formato VM documentado; percorrer os entry points de monster sets e spawn scripts, resolver fluxos/branches/eventos de forma conservadora e identificar apenas strings alcançáveis por MSG. Deve comparar original e traduzido e produzir contagens/IDs estáveis com saída local; não enviar strings extraídas, ISOs ou payloads ao GitHub. Não assumir que toda sequência imprimível é diálogo nem fazer substituições de bytes sem preservar offsets, alinhamento, pointers e tabelas. Depois da análise, decidir se cabe criar uma nova tabela de tradução/import adapter para mensagens Think e como escrever o arquivo no layer de mod.
- O comando atual do usuário baixou a versão anterior do helper em Downloads; não pedir para ele rodar novamente até a CI deste refinamento passar e haver uma etapa local coerente para executar.


### 27/12/2026 — coletor local de recursos alterados

Foi criado `tools/translation/x1_local_analysis_bundle.py` para interromper o ciclo de auditorias apenas por metadados e permitir a inspeção dos próprios bytes dos recursos locais, sem enviar ISOs ao GitHub.

- A ferramenta reutiliza o relatório `iso-pair-report.json` já gerado e reabre as duas ISOs em modo somente leitura com o extractor local do usuário.
- Indexa as três TOCs e os arquivos ISO9660, localiza todos os caminhos com diferença lógica e extrai os dois lados (original/traduzido) mantendo a estrutura de caminhos.
- Cada payload é validado novamente contra tamanho e SHA-256 presentes no relatório; um mismatch aborta a exportação em vez de gerar um pacote incompleto.
- Gera ZIPs em volumes de até 350 MiB de conteúdo lógico estimado, com manifestos por volume e resumo geral. Mantém executáveis, overlays, arquivos Think, textos, fontes, imagens, texturas, vídeos e demais recursos diferentes.
- Adia apenas formatos/contêineres reconhecidos como áudio puro: extensões .swd/.vds/.vdm/.sed/.adx/.aix/.hca/.at3/.vag/.wav/.ogg/.mp3 e os .bin sob `data/yamamoto/snd/sed/`. Os vídeos PSS/IPU e sidecars CAP não são filtrados.
- Os arquivos extraídos e ZIPs são criados exclusivamente no PC do usuário. Nenhum ISO, payload ou string de jogo é commitado ou transmitido pelo coletor.

Teste sintético `tools/translation/test_x1_local_analysis_bundle.py` adicionado ao CI Windows. O primeiro teste detectou apenas um limite irrealista na fixture (100 bytes, abaixo do mínimo de 1 MiB); a fixture foi corrigida para usar 1 MiB. Na execução CI **52179524195**, o novo teste do coletor passou, assim como todos os testes Python e PowerShell anteriores; no último registro, o job ainda estava executando o Configure/CMake e o Build Windows. Não declarar o workflow completo até a conclusão do job.

Próxima ação local: executar o coletor com o relatório e as duas ISOs já confirmadas pelo usuário. Depois, o usuário anexa os ZIPs gerados nesta conversa para análise direta dos recursos reais e avanço da integração PT-BR. Essa exportação não é um mod Zohar nem um pacote para redistribuição.


**Restrição de armazenamento definida pelo usuário (27/12/2026):** não gravar os recursos extraídos, ZIPs, relatórios novos nem arquivos auxiliares do coletor no volume C:. O espaço livre informado no C: é de aproximadamente 18 GB. A pasta de ferramentas baixadas pelo comando de execução também deve ficar no D:. O destino padrão da exportação é `D:\Zohar-LocalExport-<timestamp>\\`; os auxiliares ficam em `D:\Zohar-LocalExport-Tools\\`. A ISO PT-BR existente no C: é apenas uma entrada já existente, aberta somente para leitura; não copiar nem duplicar a imagem para outro local. Não usar C: como temporário ou staging. O D: foi escolhido para a exportação inicial; antes de uma execução que possa consumir muito espaço, verificar espaço disponível no D: e interromper com mensagem clara se não houver margem suficiente. O coletor foi atualizado para estimar o tamanho lógico total dos dois lados dos recursos selecionados e exigir essa margem mais 1 GiB livre antes de abrir as ISOs e criar ZIPs. Se não houver espaço suficiente, a exportação termina antes de criar ZIPs e solicita outro volume; nunca alternar silenciosamente para C:. O E: pode ser usado apenas se o usuário pedir ou se o D: não tiver espaço e o usuário autorizar a mudança.


### 27/12/2026 — resultado da primeira exportação local das duas ISOs

O usuário executou o coletor local com sucesso em PowerShell 5.1 em `27/12/2026 19:21`, com saída em `D:\\Zohar-LocalExport-20261227-192105`.

Resultado efetivo:
- Espaço livre detectado no destino D: `507.24 GiB`; estimativa de payload lógico para exportação `12.42 GiB`, além da reserva de `1 GiB).
- As duas ISOs foram abertas em modo somente leitura e as três TOCs + arquivos ISO9660 foram indexados.
- `1,138` recursos com diferenças lógicas foram extraídos dos dois lados (original e traduzido) e verificados contra os tamanhos e SHA-256 do relatório.
- `300` recursos reconhecidos como áudio puro ficaram adiados.
- Foram gerados `44` ZIPs, acompanhados de `RESUMO-DA-EXPORTACAO.json`; a exportação terminou sem erro de leitura/integridade reportado.
- O pacote `x1-local-analysis-part-44-of-44.zip` contém `972` recursos e tem `176,631,250` bytes (168.4 MiB). É o primeiro lote recomendado para análise direta nesta conversa, pois concentra a maior quantidade de recursos em um arquivo que cabe confortavelmente no limite normal de anexo.
- Dois pacotes com um recurso cada excedem 512,000,000 bytes: parte 06 (`517,250,156` bytes) e parte 13 (`551,022,965` bytes). Não pedir ao usuário que os anexe diretamente; o coletor precisa futuramente oferecer segmentação segura de payloads individuais ou um fluxo alternativo de transferência, sem enviar esses dados ao GitHub.
- Não solicitar 44 uploads de uma vez. Começar pela parte 44; após analisar os caminhos e tipos reais contidos, escolher os próximos pacotes de forma orientada a conteúdo, evitando upload desnecessário de mídia grande.

Próximo passo imediato: usuário anexar somente `x1-local-analysis-part-44-of-44.zip` para inspeção real dos recursos. Depois examinar o manifesto e classificar os próximos ZIPs prioritários (executáveis/overlays, textos, fontes, imagens/texturas e Think), em vez de exigir o envio indiscriminado dos 44.


### 28/12/2026 — bloqueio de anexos no ChatGPT e alternativa de acesso

O usuário informou explicitamente que não consegue anexar arquivos nesta conversa do ChatGPT. Portanto, não pedir novamente que anexe ZIPs aqui como condição para continuar; a instrução de anexar os pacotes diretamente pelo chat não é viável para ele.

Alternativa tentada: sugerida a conexão do Dropbox ao ChatGPT em 28/12/2026. O estado permanece **não confirmado** até o usuário conectar e a integração ficar disponível. Fluxo pretendido: enviar somente o pacote prioritário `x1-local-analysis-part-44-of-44.zip` (168.4 MiB, 972 recursos) para uma pasta privada no Dropbox e acessar o arquivo pela integração conectada. Não exigir link público nem expor arquivos em repositório público. Antes de prometer leitura binária de ZIP via conector, verificar as capacidades reais das ações Dropbox disponíveis após a conexão.

Se o conector não permitir recuperar os bytes do ZIP, alternativa sem anexos: desenvolver um analisador local que extraia e consolide metadados/strings relevantes em relatórios de texto compactos, para o usuário copiar o resultado do terminal e colar na conversa. Isso é uma alternativa de triagem e não substitui a inspeção de payload binário; não afirmar que os arquivos foram analisados sem acesso efetivo a eles.


### 28/12/2026 — tamanho agregado dos pacotes e estratégia de transferência

Com base nos 44 tamanhos individuais impressos pelo usuário no terminal, a soma dos ZIPs é exatamente **12,343,676,307 bytes**, equivalente a aproximadamente **12.34 GB decimais / 11.50 GiB**. Esse valor é o total agregado dos arquivos ZIP gerados, não o tamanho de um único pacote. A estimativa de 12.42 GiB exibida pelo pré-flight era o volume lógico dos payloads antes da compressão, mais a reserva adicional de 1 GiB.

O usuário não consegue anexar arquivos diretamente nesta conversa e não deve ser instruído a enviar os 44 ZIPs. A estratégia de transferência é seletiva: começar somente com `x1-local-analysis-part-44-of-44.zip` (176,631,250 bytes / 168.4 MiB), que contém 972 entradas. Após acesso real ao seu conteúdo, escolher próximos pacotes por relevância. Evitar solicitar upload de todos os ZIPs ou exigir plano de armazenamento de 12.34 GB. Se for usado Dropbox, basta transferir inicialmente esse único arquivo para pasta privada, sujeito à confirmação de conexão/acesso do conector.


### 28/12/2026 — esclarecimento do conteúdo dos 12.34 GB e cautela com upload integral

Esclarecimento importante sobre a primeira exportação: os `12,343,676,307` bytes (~12.34 GB decimal / 11.50 GiB) representam a soma dos **44 ZIPs**, que contêm os dois lados (original e traduzido, quando presentes) dos 1,138 caminhos lógicos alterados que foram selecionados. Não são 12.34 GB de uma única ISO nem uma extração integral das duas imagens. Recursos logicamente idênticos não foram incluídos. Dos 1,438 caminhos diferentes, 300 reconhecidos como áudio puro foram adiados; 1,138 restantes foram exportados. A estimativa lógica antes da compressão foi 12.42 GiB.

O usuário perguntou se deve enviar todos os ZIPs ao Dropbox. Não solicitar upload de todos por enquanto: a conta Dropbox Basic oferece 2 GB, insuficientes para o conjunto de 12.34 GB; planos com armazenamento maior podem comportar o conjunto, mas isso não resolve automaticamente a capacidade do conector ChatGPT de abrir e analisar ZIPs binários. A integração Dropbox permite localizar/adicionar arquivos a conversas e analisar formatos documentais comuns, mas o suporte a inspeção interna de arquivos ZIP ainda não foi verificado. Primeiro validar o fluxo com apenas a parte 44 (168.4 MiB) e confirmar que o ChatGPT consegue acessar e ler o conteúdo do arquivo. Só então decidir se vale transferir outros lotes. Evitar recomendar compra de plano ou upload integral antes dessa validação.


### 28/12/2026 — comparação TeraBox, Google Drive e acesso pelo ChatGPT

O usuário informou que possui amplo armazenamento no Google Drive e perguntou se TeraBox (plano gratuito anunciado com até 1 TB) ou Drive seria melhor para transferir os pacotes. Pesquisa atual em 28/12/2026:
- TeraBox anuncia 1,024 GB no plano Basic gratuito, mas como oferta limitada, com limite individual de upload de 4 GB e limite anunciado de até 20 arquivos (confirmar no app/conta antes de planejar lote). A página pública do TeraBox não apresentou conector/app oficial ChatGPT nas buscas disponíveis. TeraBox pode armazenar os 12.34 GB, porém não garante acesso binário privado para o ChatGPT; links de compartilhamento podem exigir intersticiais/autenticação, então não o tratar como solução confirmada.
- A OpenAI tem documentação oficial atual para o app Google Drive no ChatGPT; ele pode acessar arquivos e pastas da conta autorizada, mas disponibilidade depende do plano/região e do estado do app. No estado das ferramentas deste ambiente, o plugin Google Drive está `DISABLED_BY_ADMIN / NOT_AVAILABLE`; portanto não prometer que o usuário conseguirá conectá-lo sem verificar a interface real.
- Dropbox tem integração ChatGPT documentada, mas o plano gratuito é pequeno para os 12.34 GB. A integração documenta análise principalmente de PDFs/Word/planilhas/apresentações e capacidade de adicionar arquivos a conversas; não assumir que lê internamente ZIP arbitrário sem teste.
- Prioridade recomendada: como o usuário já possui espaço no Google Drive, primeiro verificar se Google Drive aparece em Configurações > Apps/Plugins para a conta dele. Se disponível, conectar a conta privada e testar acesso com somente `x1-local-analysis-part-44-of-44.zip` (168.4 MiB). Ainda precisa confirmar que o app consegue entregar/permitir leitura dos bytes de ZIP, não apenas localizar nome/metadados.
- Não solicitar compra de plano nem upload de todos os 44 ZIPs ao TeraBox antes de provar acesso real. Se Google Drive não aparecer, investigar alternativas que entreguem conteúdo binário (não apenas link/meta) antes de pedir trabalho adicional ao usuário.


### 28/12/2026 — conexão Dropbox confirmada

O usuário confirmou que conectou o Dropbox ao ChatGPT. A identidade autenticada do Dropbox foi consultada com sucesso pela integração em 28/12/2026; portanto, o conector está efetivamente disponível nesta conversa. Não é necessário instalar o aplicativo de desktop do Dropbox: o usuário pode enviar arquivos pelo site e a integração autenticada pode pesquisar/acessar o conteúdo permitido na conta.

Próximo passo assim que o usuário concluir o upload: pesquisar o Dropbox pelo nome `x1-local-analysis-part-44-of-44.zip`, obter metadados e, para análise real do pacote, usar a capacidade de download binário disponível no conector e processar o ZIP localmente, caso permitido. Não exigir link público; não alterar compartilhamento; não afirmar leitura interna do ZIP até obter e validar os bytes. Começar apenas pelo pacote 44 (168.4 MiB); não solicitar o conjunto completo de 12.34 GB antes de comprovar o primeiro fluxo.


### 28/12/2026 — primeiro ZIP encontrado no Dropbox e limitação binária confirmada

O usuário colocou `x1-local-analysis-part-44-of-44.zip` na raiz do Dropbox. O conector confirmou a conta conectada e encontrou o arquivo:
- Caminho Dropbox: `/x1-local-analysis-part-44-of-44.zip`
- Tamanho: `176,631,250` bytes (`168.45 MB`)
- Tipo: `application/zip`
- Metadata confirma `is_downloadable=true`.

A tentativa de ler o conteúdo via ação textual Dropbox `fetch` falhou de forma explícita: o conector só aceita até **5 MiB**, enquanto o ZIP tem 168.45 MB (`FILE_TOO_LARGE`). A ferramenta Dropbox `download_link` consegue gerar um URL temporário, mas esse runtime não aceitou a transferência direta pelo caminho de container (exigiu URL previamente acessado; não expor nem consumir o URL de uso único com previews). Portanto, **ainda não temos os bytes do ZIP no nosso ambiente** e não podemos afirmar que o pacote foi analisado internamente.

Decisão: NÃO pedir upload das partes 43, 42, 41 etc. Mais ZIPs grandes não corrigem o limite de leitura binária do conector. Manter somente a parte 44 no Dropbox enquanto preparamos alternativa. Próximo caminho técnico a estudar é criar um relatório local compacto, gerado a partir dos ZIPs no D:, contendo inventário completo de 972 recursos, classificação por formato/diretório, hashes/tamanhos e extração de strings/candidatos de texto relevantes. O relatório deve ficar abaixo de 5 MiB ou ser dividido em arquivos menores e ser enviado ao Dropbox, de onde o conector textual pode lê-lo. Isso permitirá triagem detalhada, mas não equivale à leitura direta de payloads binários nem substitui a necessidade futura de um fluxo binário confiável para criar o mod. Qualquer análise de bytes feita no PC deve preservar os payloads originais, hashes e dados privados localmente; não enviar ISOs/payloads brutos ao GitHub.


### 28/12/2026 — tentativa de leitura binária do ZIP via Dropbox

Após o usuário confirmar o upload, a integração Dropbox localizou e confirmou `/x1-local-analysis-part-44-of-44.zip`:
- File ID: `id:U__uatVEGdIAAAAAAAAADw`
- Tamanho: `176,631,250` bytes (`168.45 MB`)
- MIME: `application/zip`
- `is_downloadable=true`; revisão `663acbaa1669cd638f3d1`.
- Dropbox file preview foi aberto pela integração e identificou arquivo ZIP.

Tentativas de inspeção dos bytes:
- Dropbox `fetch` textual rejeita o arquivo por limite de 5 MiB (`FILE_TOO_LARGE`).
- Dropbox `download_link` emite uma URL temporária de uso único (900 s).
- `container.download` recusou a URL informando que ela precisa estar previamente aberta via web.
- `web.open` na URL temporária do Dropbox retornou erro interno / URL não acessível; repetição de `container.download` também recusou com a mesma validação. Não foi possível materializar os bytes do ZIP neste ambiente.
- Portanto, a presença, tamanho, tipo e disponibilidade para download foram confirmados, mas **o conteúdo interno dos 972 recursos ainda não foi analisado**. Não alegar que o ZIP foi aberto ou que os recursos foram inspecionados.

Próximo caminho viável: desenvolver um scanner local que abra a parte 44 diretamente no D:, valide o manifesto interno e gere um inventário textual compacto (<=5 MiB por arquivo) com caminhos, tamanhos, hashes, formatos, identificação de executáveis/overlays/Think e extração controlada de strings candidatas. O usuário poderá colocar esses relatórios .txt/.json pequenos no Dropbox; então a integração textual consegue lê-los. Planejar em etapas para não produzir strings enormes/inúteis. Preservar a capacidade de, mais tarde, obter payload binário através de uma transferência que funcione; o inventário textual é triagem e não substitui a análise binária completa. Não pedir upload das partes 43–1 até resolver o acesso binário.


### 28/12/2026 — rede do ambiente impede download do ZIP pelo link temporário

Nova tentativa de 28/12/2026: foi gerado outro URL temporário do Dropbox de uso único para o arquivo prioritário. A transferência via `container.download` continuou bloqueada pela validação de URL do ambiente. A tentativa alternativa com `curl` no container falhou antes do HTTP porque o ambiente não resolve DNS externo (`Could not resolve host: *.dl.dropboxusercontent.com`). O URL temporário expirará e não deve ser reaproveitado. Não repetir downloads diretos nem gerar novos links temporários sem uma rota com rede habilitada.

Estado consolidado:
- Upload do arquivo confirmado no Dropbox, metadados e preview conferidos.
- Bytes do ZIP não estão disponíveis no ambiente de análise.
- O leitor textual Dropbox impõe limite de 5 MiB e rejeita o ZIP de 168.45 MB.
- Web open também não consegue abrir a URL binária temporária.
- Portanto, a falha é uma limitação do caminho técnico/conectividade do ambiente, não do upload feito pelo usuário.

Próximo passo útil: escrever o scanner local e uma única rotina PowerShell para processar o ZIP 44 diretamente no D:, produzindo relatórios pequenos (<5 MiB) por categoria: inventário de arquivos, manifesto interno e hashes; strings UTF-8/UTF-16 candidatas e agrupamento por tipo de recurso; resumo de OVL/ELF executáveis e Think files. Salvar as saídas em `D:\\Zohar-LocalExport-Reports\\`, enviar só relatórios textuais compactos para Dropbox e ler com `fetch`. Os bytes do jogo/ZIP permanecem locais; os relatórios podem conter strings de jogo potencialmente protegidas, portanto preferir IDs, contagens, hashes e somente os trechos estritamente necessários. Não prometer análise real de payload binário pelo conector até obter uma solução com transferência binária habilitada.


### 28/12/2026 — GitHub descartado como transporte dos ZIPs binários

O usuário perguntou se poderia transportar o ZIP pelo GitHub para o ChatGPT. Decisão: **não usar GitHub para transferir os payloads extraídos**.
- O repositório do fork é público. Não colocar ISOs, payloads brutos extraídos, strings protegidas ou ZIPs com conteúdo do jogo no repositório, releases, issues ou artifacts públicos.
- A regra de escopo existente também proíbe hospedar/redistribuir conteúdo extraído do jogo. Não alterar essa regra para contornar a limitação de anexos.
- O conector GitHub disponível neste ambiente lê fontes/arquivos UTF-8 e rejeita respostas binárias/não UTF-8; portanto, mesmo que o usuário suba o ZIP em outro local do GitHub, isso não disponibiliza automaticamente os bytes no ambiente de análise.
- Git LFS/release assets não resolvem a limitação de acesso binário do conector e poderiam expor conteúdo protegido. Não recomendar esse caminho nem pedir upload do arquivo para GitHub.

Rota mantida: ZIP 44 permanece no Dropbox, upload confirmado. Dropbox MCP permite confirmar metadados e criar URL temporária, mas leitura textual tem limite de 5 MiB e o ambiente atual não conseguiu baixar o ZIP binário via URL externa. Não pedir uploads adicionais. Avançar com analisador local no D: para produzir relatórios textuais pequenos e específicos (inventário, formato, identificação dos principais tipos de recurso e strings/candidatos de texto), que possam ser lidos pelo Dropbox. Relatórios são triagem; não substituem acesso binário quando for preciso portar payloads. Qualquer novo método de transferência precisa ser validado com um arquivo pequeno antes de pedir trabalho ao usuário.


### 28/12/2026 — inventário público do repositório e distinção dos payloads locais

Foi consultada a árvore pública atual de `mYagoSec/project-zohar-ptbr`, branch `work/ptbr-compat`, em 28/12/2026. O repositório é público (`private=false`) e contém 3,684 entradas:
- Raízes: `.github`, `app`, `base`, `cmake`, `docs`, `engine`, `games`, `licenses`, `tests`, `tools`.
- Tipos principais: 1,480 arquivos `.h`, 1,421 `.c`, 300 `.cpp`, 126 `.md`, 73 `.txt`, 52 `.py`, 18 `.wgsl`, 12 `.cmake`, além de configs e documentação.
- Arquivos com extensões binárias relevantes verificados na árvore: seis fontes TTF da interface; dois CSV minúsculos de fixture de teste (`tests/data/x1_translation_sample/mod/text/battle.csv`, 111 bytes, e `.../scenes/ST0210.csv`, 314 bytes).
- Nenhum arquivo com extensão `.iso`, `.zip`, `.zpk`, `.pss`, `.xtx`, `.vds`, `.swd` ou `.bin` foi encontrado na árvore inspecionada.

Distinção para a conversa: o conteúdo já público é código-fonte, build, documentação, testes e ferramentas do port; não é uma cópia das ISOs nem o conjunto de recursos extraídos. Os 44 ZIPs locais têm 1,138 recursos alterados em pares original/traduzido e incluem payload de jogo. Não publicar os payloads extraídos no repositório público. Além da questão de distribuição de conteúdo do jogo, a integração GitHub deste ambiente lê arquivos de texto/UTF-8 e não baixa esses ZIPs binários para análise, então publicar os ZIPs não resolveria o bloqueio técnico. O que pode ser versionado publicamente são scripts de extração/análise, testes sintéticos, manifestos de metadados, hashes e documentação sem payloads/strings substanciais do jogo.


### 28/12/2026 — analisador local do pacote 44 para relatórios legíveis pelo Dropbox

Como a integração Dropbox consegue localizar/validar o ZIP, mas não lê conteúdo ZIP binário acima de 5 MiB, foi criado `tools/translation/x1_local_bundle_report.py`. Ele abre localmente o ZIP já extraído (não reabre ISOs nem refaz os 44 pacotes), valida o CRC do ZIP, lê `LOCAL_EXPORT_MANIFEST.json`, confere os tamanhos e SHA-256 de todos os payloads e gera:
- `part44-inventory.json`: caminhos, tipos, categorias, extensões, tamanhos, hashes, magic e contagem de strings candidatas por lado;
- `part44-strings-NNN.jsonl`: strings imprimíveis candidatas extraídas localmente de recursos não audiovisuais, com offset, lado e indicação heurística de codificação single-byte/CP1252 ou UTF-16 LE/BE. Cada relatório é limitado por padrão a 3 MiB, abaixo do limite de 5 MiB do Dropbox;
- `RESUMO-PART44.json`: guia de arquivos gerados e contagens.

O scanner não modifica o ZIP ou as ISOs, não envia payloads ao GitHub e não pretende substituir um parser definitivo: as strings são candidatas heurísticas; textos codificados em formatos/fontes proprietários, mensagens Think e tabelas referenciadas podem precisar de parsers específicos. Recursos de imagem/vídeo/áudio conhecidos são inventariados, mas não varridos como texto. Os relatórios poderão ser carregados em uma pasta privada do Dropbox e lidos via `mcp__Dropbox__fetch` (limite 5 MiB). O objetivo é evitar novo upload binário e tornar visíveis ao assistente os dados necessários para triagem/mapeamento.

Teste sintético `tools/translation/test_x1_local_bundle_report.py` criado, incluindo verificação de hashes, classificação de famílias, extração de strings, divisão dos relatórios e rejeição de caminhos inseguros. O teste foi acrescentado ao CI Windows no commit `779987b2a39f86ebacc1b7914d25cd8c12c95a6a`; execução CI `52256948150` já mostrou o novo teste e os testes Python anteriores como `success`, mas o job completo ainda estava executando os demais checks e CMake/Build no último poll.

A execução local seguinte deve mirar apenas o ZIP 44 já existente em `D:\\Zohar-LocalExport-20261227-192105\\x1-local-analysis-part-44-of-44.zip`, gravando em `D:\\Zohar-LocalExport-Reports\\part44\\`. Não solicitar novo upload do ZIP nem dos outros 43 lotes. Após gerar, carregar primeiro o inventário JSON (e apenas então selecionar os arquivos de strings prioritários).


### 28/12/2026 — fluxo sem envio de arquivos: resumo em texto pela área de transferência

O usuário esclareceu repetidamente que **não consegue enviar/anexar nenhum arquivo** nesta conversa. Não voltar a pedir anexos, não depender de upload do relatório ao Dropbox e não tratar o Dropbox como forma de enviar resultados pequenos. O arquivo 44 permanece no D:; o ZIP original também está no Dropbox, mas os bytes não são acessíveis no ambiente do assistente.

Nova decisão operacional: **nenhuma transferência de arquivos**. O analisador local roda no PC, e um gerador de resumo produz diretamente texto curto para a conversa. O usuário só precisa colar texto normal no chat, algo que já consegue fazer (como mostrou ao colar o log do PowerShell).

Foi criado `tools/translation/x1_local_chat_summary.py`:
- Lê `part44-inventory.json` e `part44-strings-*.jsonl` produzidos por `x1_local_bundle_report.py`.
- Compara candidatos originais e traduzidos por caminho, offset e codificação, lista diferenças candidatas e apresenta contagens por categoria/extensão/arquivo.
- Limita a saída a 256 KiB, com no máximo 70 pares de candidatos por padrão, cada trecho limitado a 110 caracteres. Não faz upload.
- A saída é stdout e o comando PowerShell poderá copiar o resultado com `Set-Clipboard`; o usuário cola o texto resultante diretamente na conversa. Não enviar JSON/ZIP como anexo.

Fluxo local a preparar para o usuário: baixar para D: os scripts `x1_local_bundle_report.py` e `x1_local_chat_summary.py`; executar o primeiro sobre o ZIP 44 existente em `D:\\Zohar-LocalExport-20261227-192105\\x1-local-analysis-part-44-of-44.zip` e gravar em `D:\\Zohar-LocalExport-Reports\\part44\\`; executar o segundo, direcionando stdout para um `.txt` local em D:, e copiar esse conteúdo ao clipboard com `Get-Content -Raw | Set-Clipboard`. Instrução final ao usuário: apenas Ctrl+V no chat. Não pedir Dropbox, Google Drive, GitHub upload ou anexos.

O teste sintético `tools/translation/test_x1_local_chat_summary.py` e a etapa CI foram adicionados. Aguardar resultado da execução Windows antes de fornecer bloco PowerShell definitivo. Os relatórios contêm apenas candidatos heurísticos; strings por offset não são prova de correspondência de referência. Depois da primeira síntese, criar parsers específicos para os formatos relevantes (principalmente overlays/executável e Think VM) e gerar saídas textuais menores direcionadas, mantendo os bytes locais.


### 28/12/2026 — saída final do analisador via clipboard

O comando PowerShell final não deverá pedir uploads ao Dropbox nem anexos do ChatGPT. Ele:
1. Baixa `x1_local_bundle_report.py` e `x1_local_chat_summary.py` diretamente para `D:\\Zohar-LocalExport-Tools`.
2. Processa o ZIP 44 já existente no D:, gravando relatórios intermediários em `D:\\Zohar-LocalExport-Reports\\part44-<timestamp>\\`.
3. Gera `COPIAR-NO-CHAT.txt` (UTF-8, saída limitada a 256 KiB, por padrão 70 pares e no máximo 6 exemplos por recurso).
4. Usa `Get-Content -Raw -Encoding UTF8` e `Set-Clipboard` para deixar o resumo na área de transferência.
5. O único passo do usuário é voltar a esta conversa, pressionar Ctrl+V e enviar **texto normal**. Nenhum arquivo será enviado, anexado ou carregado em nuvem.

A ordenação dos exemplos foi ajustada para priorizar executáveis/overlays, depois Think, tabelas/scripts/textos e outros recursos binários. A execução CI `52260504930` mostrou os testes do scanner e do resumo de texto como sucesso; o workflow inteiro ainda estava em andamento no último registro. Um ajuste posterior somente refinou a ordem de prioridade da amostra.


### 28/12/2026 — análise consolidada dos 44 ZIPs locais

A abordagem anterior de executar o leitor apenas contra o volume 44 foi substituída por uma rotina de lote. O volume 44 serviu como validação inicial do formato do relatório; não era necessário limitar o trabalho a ele nem pedir ao usuário 44 execuções.

Novos arquivos:
- `tools/translation/x1_local_batch_report.py`: localiza os 44 arquivos `x1-local-analysis-part-N-of-44.zip`, exige a presença de todos os volumes de 1 a 44, lê e valida previamente os manifestos internos e confere que o número do volume no nome corresponde ao manifesto. Se faltar volume, houver repetição ou divergência, interrompe antes de começar a varredura.
- Executa a inspeção dos ZIPs sequencialmente, um por vez, sem carregar os 12,34 GB de payload simultaneamente na RAM. Cada volume ganha uma subpasta de relatório, mas os resultados também são consolidados no diretório raiz: `part44-inventory.json`, `all-resource-index.jsonl`, `part44-strings-NNN.jsonl` e `RESUMO-44-PARTES.json`.
- O inventário combinado mantém o ZIP/volume de origem de cada recurso e candidato. Caminhos repetidos entre volumes são explicitamente contabilizados, sem misturar a identidade das amostras.
- `x1_local_chat_summary.py` agora lê o inventário e os JSONL consolidados e produz um único resumo, compatível com a rotina PowerShell que salva o resultado em `COPIAR-NO-CHAT.txt` e copia texto para a área de transferência.
- `x1_local_bundle_report.py` deixou de fazer uma passagem `testzip()` completa antes de reler cada payload. Em vez disso, cada membro declarado é lido uma vez, validando CRC do ZIP e SHA-256 do manifesto no mesmo acesso; membros inesperados são rejeitados. Isso evita descompactar duas vezes todo o conjunto de 12+ GiB.

Teste sintético novo `tools/translation/test_x1_local_batch_report.py`: cria 44 ZIPs de fixture, valida a execução integrada, os 44 volumes no relatório final, a preservação do ZIP de origem, o resumo único, a recusa de conjunto incompleto antes da criação do diretório e a detecção de divergência entre nome do ZIP e volume do manifesto. O CI Windows foi atualizado para executar esse teste.

A análise continua sendo uma triagem heurística de strings (single-byte/CP1252 e UTF-16), não um parser definitivo dos formatos Think/OVL ou das tabelas proprietárias. O usuário não precisa anexar nem enviar arquivos: os 44 ZIPs ficam em D:, e somente o texto curto consolidado é colado no chat. Nenhum ZIP ou payload será publicado no repositório.


Validação posterior do lote: na execução CI Windows `52264063108` (commit `b0dfe206264e19ecee4ef0befbd072fb2cc99e25`), os passos específicos do novo teste de 44 volumes e do resumo consolidado passaram, assim como os testes do inspetor e do exportador. O teste antigo do resumo inicialmente falhou apenas porque ainda esperava o rótulo anterior “Recursos no pacote”; sua asserção foi atualizada para o formato consolidado e voltou a passar. Isso confirma os testes Python relacionados à análise em lote; não equivale à conclusão de todo o build CMake da workflow.


### 28/12/2026 — correção de segurança do analisador local após execução interrompida

**Incidente e diagnóstico confirmado pelo log enviado pelo usuário**

A execução PowerShell de 28/12/2026 analisou integralmente os volumes 01–42, iniciou o volume 43 e foi interrompida pelo usuário devido ao consumo extremo de RAM/CPU. O log mostra que o volume 42 produziu 17.037.815 candidatos heurísticos, distribuídos em 1.079 arquivos JSONL de aproximadamente 3 MiB cada. O volume 43 chegou ao primeiro recurso validado (1/47); não há evidência de análise concluída dos volumes 43 e 44 nem de resumo consolidado final. Não registrar o lote como concluído.

A causa foi um defeito de desenho dos nossos scripts, não uma exigência normal do hardware: --max-report-mib 3 limitava o tamanho de cada fragmento de relatório, mas não a quantidade total de candidatos. O scanner acumulava uma lista e um conjunto Python sem teto, varria extensões binárias genéricas apesar da allowlist documentada e materializava recursos inteiros para hashing/extração. O gerador de resumo também carregava todos os JSONL antigos antes de aplicar o limite de exemplos. Um pacote com milhões de candidatos podia consumir vários GiB de memória. O usuário não deverá executar novamente o script antigo.

**Implementação substituta em work/ptbr-compat**

- tools/translation/x1_local_bundle_report.py: leitura de payload em blocos de 512 KiB com SHA-256 incremental e validação de CRC do ZIP ao chegar ao EOF; não usa archive.read() nos recursos de jogo. O scanner só captura recursos selecionados de até 4 MiB por padrão (teto absoluto de 8 MiB), aplica allowlist real de extensões e ignora .bin genérico; somente Think .bin permanece elegível. Amostra limitada por lado/pacote (12 por lado e 128 por pacote por padrão, com tetos absolutos). No Windows define prioridade abaixo do normal e faz pequenas pausas entre blocos para ceder tempo ao sistema interativo.
- tools/translation/x1_local_batch_report.py: continua sequencial, um ZIP por vez; adiciona --resume, valida os 44 manifestos antes de começar e reaproveita inventários completos existentes. Relatórios antigos com mais de 256 candidatos não têm seus JSONL descontrolados lidos nem incorporados; somente o inventário/hash verificado é reutilizado. Volumes incompletos são reprocessados e os agregados de raiz são reconstruídos por streaming.
- tools/translation/x1_local_chat_summary.py: limita a leitura a 8.192 registros JSONL por padrão e 12.000 no máximo absoluto; não carrega o despejo antigo inteiro na RAM e avisa quando a amostra foi truncada.
- Testes sintéticos ampliados para limite de amostras, exclusão de .bin genérico, retomada de volumes concluídos, descarte de 17.037.815 candidatos legados sem leitura e teto de leitura do resumo.

A rotina de retomada pretende reutilizar os relatórios completos dos volumes 01–42 e reprocessar os volumes 43–44. Os fragmentos de strings gigantes antigos permanecem no disco local e são ignorados; nenhum arquivo antigo será removido automaticamente. Confirmar os contadores de volumes reutilizados/reprocessados no log da próxima execução antes de considerar a retomada válida. Os ZIPs e os payloads permanecem locais.

**Atualização de segurança do upstream 0.4.3**

A versão publicada mais recente consultada foi a tag 0.4.3 (25/12/2026); o HEAD de main do original OpokXeno/project-zohar estava em 4ebc8d1f6e112ac6acebadc08997b18bb716949b (27/12/2026). Nenhuma escrita foi feita no repositório original. O fork não tinha releases publicadas no momento da consulta.

Foi portada para esta branch a correção upstream f622c2a4b1d3898d5b9a8464054a4d28182c8b0e (#149), que protege buffers de texto traduzido do Episode I. Foram atualizados os helpers de cópia/concatenação respeitando tokens de fonte, ícones, glyphs de dois bytes e terminadores; os cabeçalhos de correio U.M.N. e os caminhos de mensagens dos menus, combate, itens e R.G. Também foram adicionados tests/test_x1_text_overflow.c, sua entrada em tests/CMakeLists.txt e a inclusão do teste na expressão CTest do workflow Windows. Os hunks foram aplicados sobre os arquivos do fork, preservando alterações PT-BR; os 27 arquivos alterados/adicionados desse patch foram portados.

A correção upstream de leitura de recursos que ultrapassam os limites de peças de ISO (28438d8c6c5e4eb69b954345a12c6db7af0b6704) já estava presente nos leitores/conversores e na documentação do fork. A comparação encontrou faltando apenas a regressão específica em tests/test_x1_archive.cpp, que foi portada (4 hunks). O teste de conversão sintética de ISO modificada em tests/test_game_convert.cpp já estava no fork.

Também foram conferidos como já presentes no fork os principais trechos das melhorias de pipeline/warmup do commit upstream 5d288c9dcc851bd9f84272862b2fc20684104475, a correção de loops de soft-float cac364792d195852cdef613204dcbde321d97a0f, a mudança de aspecto de cutscene dfd54cff5ca4649ed64f7a2bac7d639b2a836bdc e a correção de matriz de ator oculto 86cafef3273c5b1a5d5893cb112c345bb9491df3. A nova DoF em alta resolução de 4ebc8d1 não foi portada nesta etapa: é uma mudança gráfica ampla, não bloqueia a análise de texto/conversão X1 e precisa de revisão/testes próprios. A proteção do Orgulla em Episode II também fica para a etapa X2.

**Commits e validação real**

- Atualização do scanner, lote retomável, resumo limitado e respectivos testes: commits sequenciais em work/ptbr-compat; os arquivos finais estão na cabeça registrada abaixo.
- Porte de texto seguro #149 e novo teste C: commits sequenciais em work/ptbr-compat.
- Regressão de leitura além das peças em tests/test_x1_archive.cpp: commit 472b30865c8bf02a4957aa9ee42f5e9d396f3744.
- Cabeça da branch na última checagem: 472b30865c8bf02a4957aa9ee42f5e9d396f3744. main não foi alterada; não houve merge, force-push, release ou mudança de base.
- CI Windows 52291057477 falhou inicialmente apenas na fixture recém-adicionada do resumo, que serializava uma sequência de barra-n literal em vez de separar as linhas JSONL. A fixture foi corrigida no commit 173c78bbf761728a38793b57352aeacfab98476e; na execução subsequente os testes Python de scanner, lote e resumo mostraram sucesso.
- A execução mais recente após o porte C/C++ e a regressão de arquivo é o workflow 52291950236, para o HEAD 472b30865c8bf02a4957aa9ee42f5e9d396f3744. Na atualização deste handoff o job Windows estava in progress, sem resultado final; não declarar build ou CTest completo como aprovado até a conclusão confirmada dessa execução.
- A execução anterior 52264063108 segue sendo a última validação CMake/CTest completa confirmada antes destas mudanças: 17 testes, 14 passaram e 3 foram explicitamente ignorados; isso não valida os novos helpers de texto nem o teste de overflow.

**Próxima tarefa**

1. Aguardar e registrar o resultado final do workflow 52291950236, em particular a compilação C/C++, test_x1_text_overflow e os testes sintéticos de conversão.
2. Se aprovado, fornecer uma única rotina PowerShell leve para retomar o diretório D:\Zohar-LocalExport-Reports\all-44-20261228-061723 com --resume, scanner novo, limite de 4 MiB por recurso e orçamento fixo de candidatos. Confirmar pelo log que os volumes 01–42 foram reutilizados e 43–44 reprocessados. Não usar o comando antigo com --scan-limit-mib 64.
3. Depois de receber o resumo textual limitado, identificar os recursos prioritários e preparar parsers específicos, primeiro para executáveis/overlays e Think VM; não inferir mensagens apenas por strings aleatórias ou offsets.
4. Continuar sem enviar ZIPs, ISOs, payloads ou grandes dumps ao GitHub/Dropbox/ChatGPT e sem publicar releases.


### Complemento — revisão do CI e divergência upstream (28/12/2026)

A comparação de refs também foi feita diretamente contra o HEAD upstream 4ebc8d1f6e112ac6acebadc08997b18bb716949b: a branch de trabalho é divergente, com 579 commits exclusivos do fork/branch e 24 commits upstream ainda não incorporados. Não se deve interpretar isso como autorização para merge. A revisão dos commits upstream recentes confirmou ainda que:
- A correção X1 de ordem de desenho das sombras de fonte HD (#132; b8a2e73) já está presente byte a byte em games/x1/src/main/xgl_font.c e tests/test_x1_font_hd_shadow.c.
- A otimização de conversão de filtros FMV (#136; c951c01) já está presente byte a byte em base/services/video/zv_convert.cpp/.h e tests/test_zv_filter.cpp.
- Os commits de puzzle/menu/scissor, efeitos, sombras dinâmicas e segurança de Episode II/III foram identificados como alterações específicas desses episódios; não foram copiados por cima dos arquivos divergentes do fork nesta etapa. A correção de Orgulla (#150; 3479bdc) permanece na fila da etapa X2. Os arquivos de debug/overlay do commit #131 também diferem por causa da personalização do fork e não devem ser substituídos em bloco.
- Não houve escrita no repositório original nem atualização de main.

**Correção do teste de mapeamento U.M.N.**

O primeiro CI completo após o porte #149 falhou no teste test_x1_ovl_table_bridge.py: o novo prefixo de simulação passou a ser lido por uma segunda chamada direta a x1_text dentro de x1_tskUmnSimulationInfo, deixando a função com duas chaves visíveis ao mapeador estático. A proteção do buffer em si não foi a causa. O prefixo agora é referenciado por uma macro de arquivo (UMN_SIM_INFO_PREFIX_TEXT), mantendo a mesma chamada em runtime fora do corpo analisado; o teste de mapeamento foi preservado, sem desativá-lo nem afrouxá-lo.

- CI #268, run 52291950236 / HEAD 472b30865c8bf02a4957aa9ee42f5e9d396f3744: falhou no teste de mapeamento U.M.N. acima.
- Correção aplicada em commit 8ef5b39d7e58ab0b4a293714327c4fee66b9f53b.
- CI #269, run 52292944356 / HEAD 8ef5b39d7e58ab0b4a293714327c4fee66b9f53b: na última checagem todas as suítes Python, incluindo mapeamento U.M.N., scanner dos 44 pacotes, resumo e verificações PowerShell 5.1, estavam verdes; CMake Configure terminou com sucesso; Build ainda estava em andamento, sem conclusão de compilação/CTest confirmada.
- Verificação da seleção CTest: test_x1_text_overflow já está na expressão do workflow; test_x1_archive existe como alvo CTest e seu código foi atualizado com a regressão #284, mas ainda não está na expressão do workflow. Incluir test_x1_archive na próxima alteração do CI e exigir uma execução concluída para validar essa regressão.

A cabeça atual da branch de trabalho é 8ef5b39d7e58ab0b4a293714327c4fee66b9f53b. O handoff deve ser atualizado novamente após o resultado final do CI #269 e da execução subsequente que incluir test_x1_archive.


### Complemento — cobertura real de testes CMake/CTest (28/12/2026)

A execução CI #269 (run 52292944356, código testado em 8ef5b39d7e58ab0b4a293714327c4fee66b9f53b) terminou com sucesso: Configure, Build, CTest, criação do arquivo de pacote e upload dos artefatos concluíram sem falha. CTest registrou 17/17 testes sem falhas, com test_text_forms e test_zr_image_replace_default explicitamente ignorados por suas condições de dados/dispositivo. O log completo foi conferido: test_x1_text_overflow **não foi executado** nessa execução, porque o alvo fica dentro de ZOHAR_GAME_LINK_TESTS, desativado no Windows; a presença do nome no regex não cria o alvo. Logo, #269 não valida o corpo do novo teste de overflow, embora compile a build principal com os helpers.

Para eliminar essa lacuna sem reduzir verificações, o workflow .github/workflows/ci.yml foi ampliado:
- mantém windows-2022 como build/artefato de destino;
- adiciona ubuntu-24.04 para executar os testes de game-link que usam as opções de linker GNU e que a configuração Windows exclui;
- separa os artefatos do inspetor de áudio X1 por sistema operacional, para não esperar um executável .exe no Linux;
- inclui test_x1_archive no filtro CTest, além de test_x1_text_overflow.

A execução CI #270 (run 52295072911) está associada ao commit de código cbf304ad490abe381c83203f9234c006f23addef. Na última atualização deste handoff, os jobs Windows e Linux estavam em execução; a instalação Linux e a construção da biblioteca de vídeo FFmpeg tinham terminado com sucesso e ambos os jobs haviam entrado na configuração CMake. Nenhum resultado de Build/CTest da #270 pode ser declarado ainda. Esta execução deve confirmar se test_x1_text_overflow compila e passa no Linux e se test_x1_archive passa nos dois ambientes.

Cabeça de código em validação: cbf304ad490abe381c83203f9234c006f23addef. A atualização deste handoff é documental e paths-ignore exclui PROJECT_HANDOFF.md do gatilho de CI. Sem alteração de main, merge, rebase, force-push, mudança de base ou release pública.


### Complemento — correção da configuração Linux (28/12/2026)

A ampliação de CI #270 (run 52295072911, código cbf304ad490abe381c83203f9234c006f23addef) expôs uma duplicidade CMake que o runner Windows não vê, pois ZOHAR_GAME_LINK_TESTS fica OFF nele. Na configuração Linux, tests/CMakeLists.txt declarou duas vezes o mesmo add_executable/add_test de test_x1_battle_sound (linhas 611 e 936), com mesmo arquivo fonte, bibliotecas e propriedades. O CMake encerrou a configuração com erro por nome de alvo/teste duplicado; não houve compilação nem CTest Linux nessa execução. A causa não foi a nova proteção de texto nem o leitor de arquivo da ISO.

A segunda declaração, idêntica e redundante, foi removida em commit 47372af4d985a5f14cd974c94719c88fd8adf50d. A primeira declaração original do teste foi preservada. Uma verificação estática de add_executable em tests/CMakeLists.txt confirmou que test_x1_battle_sound era o único alvo duplicado no arquivo.

CI #271 (run 52295710535), associado ao commit 47372af4d985a5f14cd974c94719c88fd8adf50d, estava pending na última checagem. A execução #270 ainda tinha o job Windows em andamento; o resultado dele deve ser distinguido do erro de configuração Linux. A validação de test_x1_text_overflow e test_x1_archive permanece pendente até o CTest do novo run confirmar que ambos realmente foram selecionados e concluídos.


### 28/12/2026 — CI verde, resumo sem strings e retomada local pronta

**CI #274 concluído com sucesso** — run `52296191702`, código validado `66892be6f479824ce741fe9594d08af8d52d9feb`.

- Jobs `linux-x86_64` e `windows-x86_64`: ambos concluídos com sucesso. Configure, Build e CTest passaram.
- Suítes Python de exportação, scanner, lote dos 44 ZIPs e resumo paste-ready: sucesso nos dois jobs.
- Linux: os alvos `test_x1_text_overflow` e `test_x1_archive` foram realmente compilados e executados; ambos passaram. CTest selecionou 22 testes, 0 falhas.
- Windows: `test_x1_archive` foi compilado e passou. CTest selecionou 18 testes, 0 falhas. `test_x1_text_overflow` é específico do bloco que requer linker GNU e foi executado no Linux, não no Windows.
- O teste de lote de 44 volumes e o novo teste de privacidade do resumo passaram nos dois sistemas.
- Algumas condições de ambiente/dados geraram testes explicitamente ignorados pelo CTest; não foram falhas.
- Job `release`: skipped. Nenhuma release pública foi criada e nenhum artefato foi publicado como release.

**Resumo que pode ser colado no chat**

O gerador `x1_local_chat_summary.py` agora é metadata-only: compara os candidatos localmente, mas não imprime o conteúdo textual extraído dos jogos. Mostra caminho, volume, offset, codificação, categorias, quantidades e comprimentos; as linhas de texto original/PT-BR são omitidas. O argumento legado `--max-text-chars` continua aceito sem efeito para compatibilidade. Os testes verificam que exemplos como `SCENE ORIGINAL` e `CENA TRADUZIDA` não aparecem no resumo. Os candidatos de texto continuam somente nos relatórios locais em D:.

**Caminhos confirmados no histórico local**
- ZIPs já existentes: `D:\Zohar-LocalExport-20261227-192105\` (ex.: `x1-local-analysis-part-44-of-44.zip`).
- Relatórios com volumes 01–42 completos e volume 43 parcial: `D:\Zohar-LocalExport-Reports\all-44-20261228-061723\`.
- Ferramentas auxiliares: `D:\Zohar-LocalExport-Tools\`.
- Reutilizar somente se as pastas `volume-01` a `volume-42` contiverem ambos `part44-inventory.json` e `RESUMO-PART44.json`. Se qualquer um estiver ausente, o PowerShell deve parar em vez de iniciar uma análise dos 44 volumes sem confirmação.

**Parâmetros da retomada a entregar**
- Baixar os três scripts atuais (`x1_local_bundle_report.py`, `x1_local_batch_report.py`, `x1_local_chat_summary.py`) de um commit fixo da branch para D:.
- Executar lote com `--resume`, `--scan-limit-mib 4`, `--max-candidates-per-side 4`, `--max-candidates-per-bundle 32` e `--max-report-mib 3`. O scanner usa blocos de 512 KiB, prioridade Windows abaixo do normal e pausa entre blocos.
- Esperado: volumes 01–42 reutilizados; volumes 43–44 reprocessados. Confirmar pelo log os números efetivos antes de confiar no resultado. Os milhares de JSONL antigos do volume 42 não são carregados nem excluídos.
- Gerar `COPIAR-NO-CHAT.txt` com `--max-records-to-read 4096`, `--max-samples 40`, `--max-per-resource 3`, e colocá-lo no clipboard. O texto não contém strings de jogo.
- O PowerShell deve validar os 44 ZIPs, a existência dos relatórios anteriores 01–42 e a disponibilidade do Python antes de iniciar; gravar logs no D:; interromper se pré-condições falharem. Não iniciar qualquer cópia para C:, nem enviar ZIPs ou payloads à nuvem.

**Estado Git**
- Cabeça de código validada: `66892be6f479824ce741fe9594d08af8d52d9feb`.
- Comparação com a `main` do fork: 587 commits à frente, 0 atrás; `main` continua intacta.
- Workflow disparou apenas jobs de build/teste; sem release. Original `OpokXeno/project-zohar` não foi modificado.
- O handoff foi atualizado após o resultado CI; mudanças documentais são ignoradas pelo gatilho do CI.

**Próxima tarefa imediata:** entregar e executar a rotina PowerShell conservadora de retomada, confirmar 42 volumes reutilizados + 2 reprocessados, depois examinar o resumo de metadados e criar uma extração local pequena e direcionada para os recursos OVL/Think prioritários. Não voltar ao scanner antigo nem pedir anexos/ZIPs.

### 28/12/2026 — retomada local dos 44 pacotes concluída

O usuário executou em PowerShell 5.1 a rotina conservadora de retomada usando o commit validado `66892be6f479824ce741fe9594d08af8d52d9feb`. A execução terminou com sucesso e confirmou:

- Os 44 ZIPs foram encontrados com o padrão correto de dois dígitos (`part-01-of-44.zip` a `part-44-of-44.zip`).
- Os relatórios completos dos volumes 01–42 foram reutilizados; os volumes 43 e 44 foram reprocessados.
- Recursos: 1.138; lados verificados por SHA-256: 2.276; bytes lógicos verificados: 13.331.181.076.
- O resumo agregado registra 48 lados varridos pelo scanner heurístico, 32 amostras limitadas e zero diferenças alinhadas por posição/codificação.
- Foram ignorados na consolidação 17.040.414 candidatos legados (incluindo 17.037.815 do volume 42); os JSONL legados permaneceram intactos no D:.
- Contagem por categoria: 831 text/script resources, 103 other binary resources, 93 battle Think programs, 92 video/caption, 14 visual e 5 executable/overlay.
- Extensões mais frequentes: .evt 491, .uml 319, .a 98, .bin 96, .pss 91, .txt 18, .jpg 7, .xtx 7 e .ovl 5.

Arquivos locais resultantes:
- Relatórios: `D:\\Zohar-LocalExport-Reports\\all-44-20261228-061723\\`
- Resumo agregado: `RESUMO-44-PARTES.json`
- Índice de recursos: `all-resource-index.jsonl`
- Resumo paste-ready: `COPIAR-NO-CHAT.txt`
- Log da execução: `batch-resume-20261228-120653.log`

**Interpretação e limites:** o resumo é um inventário/triagem, não uma prova de cobertura da tradução. O scanner genérico procura sequências imprimíveis em bytes brutos; não interpreta os formatos estruturados. Portanto, zero diferenças alinhadas não significa ausência de texto PT-BR. Os arquivos .evt são contêineres de classes Java/FL00 com strings dependentes de bytecode e contexto de chamada; .uml possui cabeçalho de página, texto e referências JPEG; o boot `SLUS_204.69` e os cinco overlays contêm strings executáveis; `data/yamamoto/think/*.bin` contém bytecode de IA de batalha, não deve ser tratado como texto comum.

Próximo passo seguro: validar a ISO PT-BR existente, somente leitura, com o preflight do Xenosaga1PythonExtractor v1.4.0 (`cli.py region` e, se a TOC impedir o relatório, a sonda metadata-only de boot/SHA-256/símbolos/overlays). Só depois decidir o uso do parser OVL e do bridge de endereços. Os dumps de strings e relatórios de mapeamento permanecem locais no D:; nunca enviar ao GitHub. As famílias .evt/.uml devem ser tratadas pelos respectivos parsers estruturais, não pelo scanner heurístico. Nenhuma ISO ou payload foi enviado ou adicionado ao repositório nesta execução.

A conferência upstream continua em 0.4.3 (publicada em 25/12/2026) e `main` em `4ebc8d1f6e112ac6acebadc08997b18bb716949b` (27/12/2026); não houve nova release identificada nesta conferência. Nenhuma escrita em `OpokXeno/project-zohar`, sem merge, force-push, rebase, release ou alteração de `main`.

### 29/12/2026 — preflight confirmado e primeiro bridge OVL executado localmente

O usuário concluiu a validação metadata-only da ISO PT-BR/USA, mantendo o disco somente para leitura. O comando `cli.py region` continua falhando ao interpretar a TOC de `XENOSAGA.00` (`TocError: bad file name at 0x029116`), mas isso não bloqueou o caminho independente de executáveis/overlays. A sonda alternativa confirmou:
- build `usa`, boot `SLUS_204.69`;
- executável com 3.441.932 bytes e SHA-256 `68ac83ce8deff9b6a1c36fe5d188a6603041379c1518523a705b7328a9ace6df`;
- 9.924 símbolos ELF;
- presença de `OV01.OVL`, `OV02.OVL`, `OV10.OVL`, `OV11.OVL` e `OV12.OVL`.

O dump especializado `txfam_ovl.py dump` foi executado com sucesso apesar da falha da TOC. Gerou localmente 8.660 linhas de referência em um JSON de 2,85 MiB. Em seguida, `x1_ovl_table_bridge.py` foi executado em modo report-only para as seis famílias, sem criar mod ou alterar tabelas:
- MAIN: 384 consideradas, 382 mapeadas, 2 não resolvidas, 1 chave conflitante;
- OV01: 823 consideradas, 799 mapeadas, 24 não resolvidas, 3 chaves conflitantes;
- OV02: 20 consideradas, 20 mapeadas, nenhuma pendência;
- OV10: 128 consideradas, 128 mapeadas, nenhuma pendência;
- OV11: 8 consideradas, 8 mapeadas, nenhuma pendência;
- OV12: 86 consideradas, 86 mapeadas, nenhuma pendência.

Consolidação das famílias: 1.449 linhas consideradas; 1.423 associações estruturais aceitas (98,21% das consideradas); 26 linhas não resolvidas. Essas 26 incluem oito linhas que participam de quatro chaves com conflito de texto (uma chave MAIN e três OV01), além de 18 ambiguidades OV01. Os quatro conflitos de chave são `menu_shop_quit_text`, `eth_name_auto_revive_text`, `eth_name_hp_half_text` e `eth_name_st_lock_text`. As ambiguidades OV01 se devem a um contexto de proprietário truncado e a strings compartilhadas entre tabelas de registros (incluindo `engNameTbl`, `frmNameTbl`, `playerNameTbl`, `sklNameTbl` e `accNameTbl`); dois registros compartilham ainda uma outra tabela cujo nome saiu truncado na captura do console e precisa ser recuperado localmente, sem adivinhar o identificador.

O diagnóstico metadata-only calculou 7.211 registros efetivamente ignorados por falta de proprietário/tabela registrada. Correção de interpretação: o campo histórico `ignored_non_table_rows` do bridge é calculado como `input_rows - considered` para cada relatório e, portanto, não é uma contagem de ignorados exclusiva daquela família; para o total real foram somados os arrays `ignored` dos seis relatórios.

**Limites de interpretação:** 98,21% mede correspondência estrutural entre referências do executável/overlay e chaves conhecidas das tabelas Zohar; não mede porcentagem da tradução PT-BR recuperada nem cobertura de conteúdo visível. Os próprios relatórios preservam flags `hide`/`lock`, e parte dos registros estruturalmente mapeados é marcada como texto de desenvolvedor, formato de debug, caminho de arquivo, identificador, dado binário ou outro item não destinado ao jogador. Mesmo uma linha com flags nulas ainda exige comparação com o texto-base da tabela e validação de codificação/fontes antes de entrar no mod.

Arquivos locais em `D:\\Zohar-LocalExport-Reports\\all-44-20261228-061723\\ovl-static-bridge-20261228-131000\\`:
- `x1-ovl-rows.json` e os seis `*-map.json` contêm strings extraídas e permanecem exclusivamente locais; não anexar, enviar ou commitar.
- `aggregate-counts-only.json` e `bridge-diagnostics-counts-only.json` contêm somente contagens/metadados sanitizados.

**Próxima etapa:** produzir uma auditoria local redigida das 26 pendências, exibindo apenas IDs/chaves, endereços, proprietários, índices, flags e fingerprints (hash/comprimento), nunca strings. Resolver ou manter explicitamente excluídas as ambiguidades e conflitos. Em paralelo, comparar as associações estruturalmente válidas com os valores atuais das tabelas inglesas do Zohar para distinguir conteúdo realmente diferente da ISO das entradas que já são equivalentes. Só depois definir o conjunto de importação elegível e validar o adaptador/codificação/fontes; ainda não criar nem instalar mod.

Nenhum payload, texto extraído, ISO, dump ou relatório contendo strings foi enviado ao repositório. Não houve alteração em `main`, merge, rebase, force-push, release ou escrita no upstream.

### 29/12/2026 — auditoria redigida das 26 pendências do bridge

O usuário executou a auditoria local por fingerprints a partir dos seis relatórios OVL e do dump de 8.660 linhas. O resultado confirmou:
- 26 pendências, todas com exatamente uma correspondência pelo ID no dump original;
- 18 ambiguidades e 8 linhas de conflito, distribuídas por quatro chaves (uma MAIN e três OV01);
- os oito conflitos têm pares de conteúdo distintos, comprovados por SHA-256 e comprimentos, sem strings decodificadas no console;
- MAIN: conflito da chave `menu_shop_quit_text` entre os endereços `004db108` e `004db158`, com comprimentos de 5 e 4 caracteres e owners `(none)` e `msg00.1`;
- OV01: conflito de `eth_name_hp_half_text` no owner `ba` (dois registros de comprimentos 15 e 7); conflito de `eth_name_st_lock_text` no owner `bb` (9 e 7); conflito de `eth_name_auto_revive_text` no owner `bb` (9 e 12);
- as 18 ambiguidades OV01 incluem uma `bltNameTbl` com metadados de owners truncados, onze linhas de `sklNameTbl` compartilhadas com `accNameTbl` (nove) e `ma` (duas), e seis linhas de `engNameTbl`/`playerNameTbl` compartilhadas com `frmNameTbl` e entre si.

A saída redigida comprova que hashes/IDs/endereço são suficientes para identificar as linhas sem divulgar texto; os relatórios completos continuam exclusivamente em D:. Uma cópia manual do script de diagnóstico no console usou uma verificação por ponto literal em vez do caractere Unicode de reticências para marcar owner truncado; esse detalhe torna o campo derivado `additional_owners` apenas auxiliar. A classificação original do bridge (que reconhece `…`) é a autoridade para os casos truncados. Não inferir nome completo de owner truncado nem alterar associações por heurística.

**Revisão do código-fonte relacionada aos conflitos:** `main.en.txt` contém duas chaves de texto distintas para os dois endereços registrados como `menu_shop_quit_text`; o mapa MAIN deliberadamente preserva o conflito em vez de escolher uma chave por comprimento. O teste `test_duplicate_main_address_key_conflict_is_not_silently_resolved` protege esse comportamento. `data_eth_name_get.c` declara os ponteiros `ba[14]` e `bb[12]` com células de texto registradas; os conflitos em um mesmo índice não devem ser resolvidos apenas por ordem, tamanho ou owner. Todos os casos devem ser cruzados com bytes retail e referências reais.

**Próxima etapa recomendada e já suportada no fork:** executar `tools/translation/x1_executable_readback.py` com a ISO USA original local (`D:\\Downloads\\Xenosaga Episode I - Der Wille zur Macht (USA).iso`) como `--original-iso` e a ISO atual em `C:\\Users\\Yago\\Desktop\\Demais pastas\\xdelta\\Xenosaga Episode I - Der Wille zur Macht (USA).iso` como `--translated-iso`. O read-back usa o extractor v1.4.0, segue os ponteiros retail até os endereços na ISO traduzida, verifica concordância de todas as referências e armazena somente hashes, comprimentos e payloads base64 dos bytes alterados — nunca texto decodificado. A saída contém dados sensíveis de jogo e deverá ficar exclusivamente em D:. Uma camada de normalização pode então indexar os registros pelas IDs atuais derivadas de `targets[].translated_va` e cruzá-los com os seis bridge maps; só registros alterados, legíveis e com referências concordantes podem avançar ao adaptador. Conflitos/ambiguidades de chave seguem excluídos até resolução estrutural. O adaptador mantém recusas para linhas bloqueadas/ocultas e usa os bytes raw para evitar re-encoding.

Nenhum dos 26 casos foi resolvido automaticamente, nenhum CSV de tradução foi alterado e nenhum mod foi criado. Não houve alteração de código do jogo, ISO, main, upstream, merge, rebase, force-push ou release.


### 29/12/2026 — read-back retail concluído e correlacionado com as seis famílias

O usuário executou a comparação somente-leitura entre a ISO USA original e a ISO PT-BR atual, usando o x1_executable_readback.py do snapshot local do fork e o extractor v1.4.0. A rotina gerou o relatório completo com bytes Base64 e um índice normalizado por IDs atuais, ambos exclusivamente locais em D:.

**Diretório desta execução**
- D:\Zohar-LocalExport-Reports\all-44-20261228-061723\ovl-static-bridge-20261228-131000\retail-readback-20261229-094508\
- Read-back completo (contém bytes Base64; privado): x1-executable-readback.json.
- Índice normalizado por IDs atuais (contém bytes Base64; privado): x1-executable-readback-current-ids.json.
- Resumo agregado sem strings/bytes: readback-bridge-counts-only.json.
- Log: readback-log.txt.

**Resultado da comparação**
- 9.189 registros originais; API read-back complete.
- 9.335 referências de destino; 9.335 IDs atuais únicos; zero colisões e zero destinos inválidos.
- No nível dos registros originais: 1.025 alterados com referências concordantes; 7.596 inalterados; 568 divergências de referência; zero registros ilegíveis. Há um registro só na ISO traduzida.
- As contagens por executável incluem registros que também aparecem na categoria de divergência: 1.593 alterados brutos no agregado por executável não são 1.593 traduções seguras. As 568 divergências continuam excluídas.

**Correlação exata com os seis bridge reports**
A interseção das 1.423 associações estruturais aceitas com os IDs atuais do read-back produziu:
- MAIN: 280 alterados concordantes, 101 inalterados, 1 sem read-back.
- OV01: 534 alterados concordantes, 265 inalterados.
- OV02: 7 alterados concordantes, 7 inalterados, 6 com divergência de referência.
- OV10: 8 alterados concordantes, 120 inalterados.
- OV11: 8 alterados concordantes.
- OV12: 52 alterados concordantes, 34 inalterados.

Totais da interseção mapeada: 889 registros alterados com referências concordantes, 527 inalterados, 6 divergências de referência e 1 registro sem read-back. Não se deve somar esta contagem à categoria de pendentes.

As 26 pendências estruturais foram todas correlacionadas: 20 alteradas com referências concordantes e 6 inalteradas. Elas continuam fora do conjunto de importação porque o bridge não conseguiu provar a chave/owner de forma inequívoca; não atribuir automaticamente os conflitos de menu_shop_quit_text, eth_name_auto_revive_text, eth_name_hp_half_text e eth_name_st_lock_text, nem as 18 ambiguidades OV01.

**Comportamento do adaptador revisado**
O x1_text_import_adapter.py aceita a tabela rows do read-back normalizado, importa os bytes exatos sem decodificar/re-encodar, verifica Base64/SHA-256 e exige references_agree == true e changed == true. Registros inalterados são ignorados; divergências/ausências são recusadas; flags lock são sempre recusadas e hide é recusada sem opt-in. Duplicatas de chave com bytes diferentes são recusadas. Os testes sintéticos do adaptador cobrem esses gates. Nenhum opt-in será usado nesta rodada.

**CSV-base original já conhecido — não perguntar novamente ao usuário**
Uma extração anterior, feita pelo zmod.exe 0.4.1 com configuração padrão e sem --data-dir, foi registrada em:
%TEMP%\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\text\
Os seis CSVs e suas contagens originais:
- menus.csv: 685 linhas;
- battle.csv: 1.254;
- title-and-terminal.csv: 104;
- card-game.csv: 416;
- casino.csv: 69;
- agws-game.csv: 123.
O PROJECT_HANDOFF.md registra ainda o executável de extração: C:\Users\Yago\Desktop\Demais pastas\zohar-0.4.1-windows-x86_64\zohar-0.4.1-windows-x86_64\zmod.exe. Como %TEMP% pode ser limpo pelo Windows, a próxima rotina deve verificar os seis arquivos. Se a base ainda existir e as contagens/schema baterem, reutilizá-la sem escrita. Se estiver ausente, reextrair somente as seis fontes text/main.en.txt, text/ov01.en.txt, text/ov02.en.txt, text/ov10.en.txt, text/ov11.en.txt, text/ov12.en.txt para um novo diretório em D:, usando o mesmo zmod.exe e configuração padrão; nunca sobrescrever a base antiga.

**Próxima etapa operacional**
Preparar, em pasta isolada nova dentro de D:\Zohar-LocalExport-Reports\, seis CSVs candidatos completos com o adaptador, usando:
- os seis bridge reports em D:\Zohar-LocalExport-Reports\all-44-20261228-061723\ovl-static-bridge-20261228-131000\;
- o índice local x1-executable-readback-current-ids.json acima;
- os seis CSVs-base originais listados acima;
- o adaptador do snapshot fixo local D:\Zohar-LocalExport-Tools\project-zohar-ptbr-4d5d4eae0bbb89f0e16574dcf7bb86605fb06fed\tools\translation\x1_text_import_adapter.py.

O runner PowerShell deve validar previamente as entradas e os números de linhas dos CSVs, chamar o adaptador uma vez por família sem --include-hidden/opt-ins, conservar logs e relatórios somente em D:, e imprimir apenas contagens agregadas. Recusas esperadas por hide/lock, referência divergente ou read-back ausente devem ser reportadas separadamente; qualquer outro motivo exige revisão, sem interromper a preservação dos candidatos anteriores. Não rodar zmod diff/check, não integrar drafts anteriores, não gerar ZPK e não instalar nada nesta etapa.

**Responsabilidade de documentação:** todos os próximos comandos que gerarem arquivos devem registrar antecipadamente os caminhos de entrada/saída, comando/ferramenta, arquivos esperados e localização dos logs; depois da execução, registrar contagens, hashes relevantes, status e decisão. Antes de perguntar ao usuário onde um artefato está, consultar este handoff e reutilizar o caminho registrado. Se um diretório temporário estiver ausente, preparar uma recriação controlada com destino explícito em D: em vez de pedir ao usuário para procurar pastas.

Nenhuma ISO, imagem, dump, string extraída, JSON com bytes Base64 ou payload foi enviado ao GitHub. Sem alteração de main, upstream, merge, rebase, force-push ou release.


### 29/12/2026 — runner PowerShell preparado para os seis candidatos do read-back

Foi preparado um runner local para executar o próximo gate sem depender de o usuário localizar manualmente diretórios ou repetir decisões antigas.

- Artefato entregue no chat: x1-prepare-readback-candidates.ps1.
- Destino local recomendado: D:\Zohar-LocalExport-Tools\x1-prepare-readback-candidates.ps1.
- SHA-256 do arquivo entregue: 9458cc9c0255956f85577d1e06e332ba0c7ed105582b154da6507d2dbdb3a639.
- Compatibilidade pretendida: Windows PowerShell 5.1.
- Usa os caminhos já registrados para o zmod.exe 0.4.1, o snapshot do adapter, os seis bridge reports e o read-back normalizado.
- Primeiro valida a base antiga em %TEMP%\x1-zohar-base-babb94a78ded4fa59b5e089b6f9768c2\text\. Se estiver ausente/incompleta ou as contagens/schema não coincidirem, extrai somente as seis tabelas de texto para um novo diretório base-refresh dentro do novo RunRoot em D:; não sobrescreve a base antiga.
- Executa o x1_text_import_adapter.py sequencialmente para MAIN, OV01, OV02, OV10, OV11 e OV12, usando --raw-readback e sem --include-hidden/qualquer opt-in.
- Os candidatos completos ficam em RunRoot\candidate\<familia>\text\<arquivo.csv>; os relatórios detalhados do adapter ficam em RunRoot\adapter-reports\; stdout/stderr ficam em RunRoot\logs\; o resumo sem strings/bytes fica em candidate-counts-only.json.
- Confere contagens de base/bridge, preservação de id/context/original e conta as alterações de text. Classifica separadamente recusas hidden, locked, divergências, ausência de read-back e outros motivos.
- Não executa zmod diff/check, não integra drafts anteriores, não cria ZPK e não instala/edita ISO nem packs. O runner ainda não foi executado pelo usuário; aguardar as contagens do console antes de escolher a próxima operação.


#### Correção do SHA-256 do runner entregue

Após uma revisão final do runner PowerShell, o arquivo entregue foi atualizado antes de qualquer execução local. O SHA-256 válido da versão final é:
b5b16c17e78abfb891d8e4f18d3036b7d6889da26505a4b28192aa51eecbd312

Este hash substitui o hash provisório anotado no complemento anterior. Ainda não há execução local confirmada.


### 29/12/2026 — diagnóstico do primeiro runner e correção do Python launcher

A primeira execução local do runner ocorreu em PowerShell 5.1 e concluiu corretamente:
- validação dos pré-requisitos, dos seis bridge reports e do read-back;
- identificação de que a base em %TEMP% estava ausente/incompleta;
- nova extração somente das seis tabelas de texto, com as seis contagens/schema esperadas.

A execução parou ao iniciar a família MAIN. O log local main-adapter.stderr.txt registrou literalmente Unknown option: -3, seguido do usage de C:\Users\Yago\AppData\Local\Programs\Python\Python312\python.exe; o stdout estava vazio. Portanto, o adaptador Python não chegou a processar a entrada. A causa foi o runner anexar -3 à invocação de um executável python.exe; essa opção pertence ao launcher py.exe, não ao interpretador Python. Não é erro do read-back, dos CSVs nem das traduções.

Diretório da tentativa que falhou:
- RunRoot: D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\
- Base recém-extraída e validada, reutilizável: D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh\text\
- Logs do primeiro ensaio: D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\logs\
- main-adapter.stdout.txt vazio; main-adapter.stderr.txt contém apenas a falha de opção -3.
- Nenhum CSV candidato foi produzido pelo adaptador nessa tentativa; o zmod extract e a validação da base, por outro lado, foram bem-sucedidos.

Runner PowerShell corrigido entregue no chat:
- Nome: x1-prepare-readback-candidates.ps1
- Destino local: D:\Zohar-LocalExport-Tools\x1-prepare-readback-candidates.ps1
- SHA-256 da versão corrigida: 526c438a270d16aca236f242955e300ddd617aeb8fcc35e6787b7c58c2a53867
- Agora prefere localizar e validar python.exe --version (Python 3.x), invocando o interpretador diretamente sem -3; só usa py.exe -3 como fallback quando o launcher real é localizado e validado.
- Inclui notificação sonora e balloon do Windows em conclusão e falha, além dos logs por família.
- A execução seguinte deve passar a base já validada por -BaseRoot D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh, evitando nova extração.
- O runner corrigido ainda não foi executado; nenhum candidato, ZPK, diff/check ou instalação foi gerado.

A alteração desta etapa é somente documental no fork e o artefato PowerShell foi entregue fora do repositório. Nenhum payload, ISO, CSV de conteúdo, read-back Base64, relatório detalhado ou string do jogo foi adicionado ao GitHub. Sem mudança em main/upstream, merge, rebase, force-push ou release.


### 29/12/2026 — segunda falha de validação CSV e correção do runner

A execução do runner corrigido para o launcher Python localizou Python 3.12.10, reutilizou a base reextraída previamente em D: e iniciou a família MAIN. O adaptador gerou o CSV candidato, mas a validação posterior do runner interrompeu a etapa com `Candidate changed protected CSV metadata (original)`. Essa validação antiga usava `Import-Csv` do Windows PowerShell 5.1 para comparar os campos protegidos.

Foi preparado um diagnóstico Python separado para comparar os CSVs com o módulo `csv`, o mesmo parser do adaptador. A primeira versão desse diagnóstico foi entregue e gravada localmente como `D:\Zohar-LocalExport-Tools\x1-csv-metadata-diagnostic.py`, porém sua chamada por `& python.exe ... 2>&1` no PowerShell 5.1 foi interrompida como `NativeCommandError` ao receber traceback do processo nativo; a mensagem interna do traceback não foi capturada de maneira confiável e nenhum resultado de comparação foi obtido. Portanto, não registrar essa tentativa como prova de diferença ou igualdade dos dados.

**Correção implementada no runner:**
- `Compare-CandidateWithBase` deixa de usar `Import-Csv` do PowerShell para comparar metadados de candidatos.
- O runner grava `compare_candidate_csv.py` dentro de cada RunRoot e executa-o pelo mecanismo nativo de captura já existente (`Invoke-NativeCapture`), redirecionando stdout/stderr para logs em D:.
- O checker Python usa `csv.DictReader`, verifica exatamente os quatro cabeçalhos esperados (`id,context,original,text`), compara `id`, `context` e `original` linha por linha, conta mudanças em `text` e registra somente contagens, número da linha, campo, comprimentos e fingerprints SHA-256 truncados. Nunca grava/imprime o texto das tabelas.
- A falha de metadados continua bloqueando a família; não foi removida nem afrouxada a proteção.
- O checker foi testado localmente com CSV sintético contendo aspas, vírgulas e newline dentro de campos: CSV idêntico passou; alteração somente em `text` passou e contou uma alteração; alteração em `original` falhou com código 3 e identificou o campo/registro por fingerprints, sem imprimir o conteúdo.

Nova versão entregue fora do repositório:
- Arquivo: `x1-prepare-readback-candidates.ps1`
- Destino local: `D:\Zohar-LocalExport-Tools\x1-prepare-readback-candidates.ps1`
- SHA-256: `2fd9d69aafb02a2051879b929ac63df9f4ef37a344e811756d78e9f8491e8ad6`
- A execução ainda não foi testada pelo usuário.
- Para a próxima tentativa, reutilizar a base já validada com `-BaseRoot D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh`; não é necessário reextrair as seis tabelas.

Estado dos arquivos locais: a execução em `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-185629-636c8755\` já produziu pelo menos o candidato MAIN antes da validação PowerShell interromper a etapa. Preservar essa pasta como evidência; não sobrescrever ou apagar. Não há confirmação de que os metadados estejam alterados ou intactos até a nova comparação Python. O diagnóstico PowerShell que falhou não modificou os CSVs. Nenhum ZPK, `zmod diff/check` ou instalação foi executado; as ISOs continuam somente leitura.

O runner corrigido mantém alertas sonoros/notificação do Windows em sucesso e falha. Não foram enviados ao GitHub CSVs candidatos, conteúdo de jogo, JSON Base64, relatórios detalhados, fingerprints locais ou logs. Esta atualização é apenas documental na branch `work/ptbr-compat`; sem alteração de `main`/upstream, merge, rebase, force-push ou release.


#### Reenvio do runner em formatos alternativos para contornar falha de download

Como o usuário informou que o link do arquivo .ps1 não estava baixando, foram criadas cópias de distribuição com o mesmo conteúdo byte a byte:
- `x1-prepare-readback-candidates-2fd9d69a.ps1` — SHA-256 `2fd9d69aafb02a2051879b929ac63df9f4ef37a344e811756d78e9f8491e8ad6`.
- `x1-prepare-readback-candidates-2fd9d69a.txt` — o mesmo SHA-256 acima; cópia textual para navegador que bloqueie a extensão `.ps1`.
- `x1-prepare-readback-candidates-2fd9d69a.zip` — contém a cópia `.ps1`; SHA-256 do ZIP `6312ee9805999aa19c5cba20a96a880bd47dbf976284b9bf5a89768d4926524e`.

As cópias foram verificadas no ambiente de trabalho. O runner original e seu conteúdo não foram alterados nesta operação. A execução local pelo usuário ainda está pendente; manter a base validada e passar `-BaseRoot D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh` para evitar reextração. Nenhum dado do jogo foi incluído nos artefatos.


### 29/12/2026 — geração dos seis candidatos de importação concluída

O usuário executou com sucesso o runner corrigido `x1-prepare-readback-candidates.ps1` (SHA-256 `2fd9d69aafb02a2051879b929ac63df9f4ef37a344e811756d78e9f8491e8ad6`) em Windows PowerShell 5.1, usando Python 3.12.10 e a base reextraída/validada na execução anterior. O runner reutilizou a base por `-BaseRoot`, sem repetir a extração.

**Execução concluída**
- RunRoot: `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-191225-8a638f24\`
- Base usada: `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh\text\`
- Candidatos CSV completos: `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-191225-8a638f24\candidate\`
- Relatórios detalhados do adaptador (privados): `...\adapter-reports\`
- Logs: `...\logs\`
- Resumo seguro: `...\candidate-counts-only.json`
- Os seis CSVs foram confirmados por `CSV=True`; a comparação baseada em Python validou a preservação dos campos protegidos `id`, `context` e `original`. Os CSVs candidatos completos foram escritos, um por família.

**Contagens confirmadas pelo console**

| Família | Base | Bridge | Importadas | Recusadas | Inalteradas | Hide | Lock | Divergências | Sem read-back | Outros | Warnings |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MAIN | 685 | 382 | 238 | 86 | 58 | 35 | 50 | 0 | 1 | 0 | 0 |
| OV01 | 1.254 | 799 | 497 | 37 | 265 | 21 | 16 | 0 | 0 | 0 | 0 |
| OV02 | 104 | 20 | 7 | 9 | 4 | 3 | 0 | 6 | 0 | 0 | 0 |
| OV10 | 416 | 128 | 8 | 8 | 112 | 3 | 5 | 0 | 0 | 0 | 0 |
| OV11 | 69 | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| OV12 | 123 | 86 | 2 | 74 | 10 | 8 | 66 | 0 | 0 | 0 | 0 |
| **Total** | **2.651** | **1.423** | **760** | **214** | **449** | **70** | **137** | **6** | **1** | **0** | **0** |

A soma das seis famílias fecha: 1.423 mappings = 760 importadas + 449 inalteradas + 214 recusadas. As 214 recusas estão inteiramente explicadas por 70 recusas hide, 137 lock, seis divergências de referência e um read-back ausente. Não houve outros motivos nem warnings. A saída do adaptador de código 1 nas famílias com recusas foi intencional/documentada pelo runner; as tabelas CSV foram escritas e verificadas, e não representa falha de geração.

**Interpretação e guardrails**
- As 760 linhas importadas representam bytes traduzidos recuperados de forma concordante e mapeados às seis tabelas; não equivalem a 760 textos necessariamente distintos, nem a uma porcentagem de cobertura do jogo.
- `hide` e `lock` permaneceram protegidos, sem opt-ins. Os seis casos com divergência em OV02 permaneceram de fora. As 26 pendências estruturais anteriores continuam excluídas; não foram resolvidas por comprimento/ordem/heurística.
- Os seis CSVs são candidatos de trabalho, não um mod validado nem um ZPK. Ainda não foram executados `zmod diff`, `zmod check`, criação de pack ou instalação. Nenhuma ISO foi modificada; os drafts anteriores permaneceram intactos.
- Não solicitar ao usuário os CSVs, relatórios detalhados ou logs completos; usar somente `candidate-counts-only.json` e logs sanitizados se uma próxima auditoria agregada for necessária. Manter conteúdo textual e payloads Base64 apenas localmente no D:.

**Próxima decisão técnica:** fazer revisão agregada dos seis candidatos e confirmar requisitos/limites de `zmod diff` e `zmod check` antes de executar validação formal. Essa fase deverá usar apenas a pasta `candidate` desta execução; não integrar drafts anteriores, não produzir ZPK nem instalar até uma etapa posterior claramente separada.

Nenhum dado do jogo, CSV, dump, JSON Base64 ou relatório detalhado foi enviado ao GitHub. Esta entrada é apenas documentação neste fork, branch `work/ptbr-compat`; sem alteração de `main`/upstream, merge, rebase, force-push ou release.


### 29/12/2026 — runner local para gerar e validar o mod de texto com zmod

Após a geração bem-sucedida dos seis CSVs candidatos (760 linhas alteradas), foi feita revisão do fluxo real de `zmod` antes de preparar a etapa seguinte. Foram consultados na branch `work/ptbr-compat`:
- `docs/modding/zmod.md`, `docs/modding/text.md`, `docs/modding/first-mod.md` e `docs/modding/troubleshooting.md`;
- `tools/zmod/zmod_tool.cpp`, `base/services/mod/zmod_text.cpp`, `base/include/zohar/zmod.h`;
- `games/x1/convert/x1_text_forms.cpp` e `engine/convert/zgc_game_text.cpp`.

Confirmações do código/documentação:
- A árvore editada deve ter as tabelas em `text/<arquivo>.csv`; `zmod diff` produz uma pasta de mod com somente as linhas em que `text != original` e cria `mod.toml` quando ausente.
- O parser aceita os quatro campos `id,context,original,text` em UTF-8. O importador do Episode I passa o texto por `zgc::encode_game_text`, que reconhece tags hexadecimais `{XX YY ...}` como bytes literais; em seguida, valida existência do ID, preservação da sequência de placeholders/conversões e limites de tamanho de células/script.
- `zmod check` reporta quantas linhas mudam em cada tabela e termina com o resumo `N errors, M conflicts with K active mods`; o exit code 1 representa erros de validação.
- `--mods-folder` é aceito por `zmod check`; o runner usa uma pasta vazia isolada para a análise de conflitos não depender dos mods já instalados no perfil do usuário.
- Nenhuma etapa requer `zmod pack`; o produto desta fase será somente uma pasta de mod local preservada em D:.

**Runner preparado (ainda não executado no Windows do usuário):**
- Artefato: `x1-validate-readback-candidates-143c81ad.txt`, cópia byte a byte do script PowerShell.
- SHA-256 do TXT e do PS1 correspondente: `143c81adc0a4ddcc47827e355eadad04e744c55ea9ce4ed458b608a9049bd151`.
- Script instalado/executado pelo wrapper como `D:\Zohar-LocalExport-Tools\x1-validate-readback-candidates.ps1`.
- Entradas padrão: candidatos em `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-191225-8a638f24\candidate\`; CSVs-base em `D:\Zohar-LocalExport-Reports\x1-readback-candidates-20261229-184941-f067f992\base-refresh\text\`; zmod.exe 0.4.1 no caminho já registrado; Python 3.12.10 no caminho já confirmado.
- Primeiro valida os seis CSVs contra a base com Python, incluindo schema/linhas/IDs, preservação exata de `id`, `context` e `original`, `base.text == base.original`, sintaxe estrita das tags raw e contagens esperadas por família; prepara cópia isolada em `edited-tree\text\` sem alterar fontes.
- Executa `zmod diff` para gerar `candidate-mod\` (seis CSVs + `mod.toml`); em seguida verifica via Python que somente os seis arquivos esperados existem e que as 760 linhas alteradas foram preservadas byte/campo a campo.
- Executa `zmod check` usando `empty-active-mods\` e registra os logs e as categorias agregadas de erro. Só marca PASS se seis tabelas/760 linhas forem lidas, zero erros, zero conflitos e zero mods ativos; caso contrário preserva a pasta e notifica revisão.
- O runner não chama `zmod pack`, não cria ZPK, não instala/copia o mod para o perfil, não escreve na ISO, não modifica a base nem os candidatos. Todo o staging, relatórios e logs ficam abaixo do RunRoot em `D:\Zohar-LocalExport-Reports\` (incluindo a saída da verificação de versão do Python; não escreve mais em `%TEMP%`).
- Sons e notificações Windows distinguem sucesso, revisão e falha.

**Validação já executada do verificador Python embutido (somente dados sintéticos):**
- `py_compile`/`compile()` passou.
- Precheck sintético com seis tabelas e exatamente 760 tags raw alteradas passou e criou seis CSVs staged.
- Verificação sintética do output semelhante a `zmod diff` passou, preservando exatamente 760 linhas em seis tabelas.
- Teste negativo alterando `original` foi corretamente recusado com fingerprint de ID e sem revelar texto.
- O processo/fluxo real `zmod diff` + `zmod check` ainda não foi executado e o script PowerShell completo não foi executado por Windows PowerShell 5.1 neste ambiente; não afirmar aprovação real antes do console do usuário.

Próxima execução: baixar o TXT, copiá-lo automaticamente como PS1 com verificação SHA-256 e executá-lo em PowerShell 5.1. O wrapper deve manter toda a saída no D:, passar `-ExecutionPolicy Bypass` apenas ao processo filho e mostrar o som/notificação do runner ao terminar. Nenhum usuário precisa editar ou converter o TXT manualmente.

Sem alteração de código do jogo, sem payload/strings/CSV/read-back Base64/logs detalhados enviados ao GitHub. Esta atualização é documental nesta branch `work/ptbr-compat`; nenhuma mudança em `main`/upstream, sem merge, rebase, force-push, PR ou release.


### 29/12/2026 — primeira validação real com zmod: um placeholder recusado

O usuário executou o runner `x1-validate-readback-candidates` em Windows PowerShell 5.1. Resultados confirmados no console:
- Precheck Python passou: os seis candidatos/base foram encontrados, metadados protegidos preservados e exatamente 760 linhas alteradas verificadas.
- A árvore temporária combinada foi criada sem alterar a árvore candidate de origem.
- `zmod diff` terminou com exit code 0.
- Auditoria Python do mod gerado passou: exatamente seis tabelas e 760 linhas, correspondentes aos candidatos.
- `zmod check` terminou a análise com um erro, zero conflitos e zero mods ativos; o runner classificou o único erro como `placeholder_conversion` (mensagem do zmod sobre diferença na sequência de conversões/format placeholders).
- O mod local foi preservado em `D:\Zohar-LocalExport-Reports\x1-zmod-candidate-validation-20261229-193502-7a1cbc1b\candidate-mod\`. Logs em `...\logs\zmod-check.stdout.txt` e `zmod-check.stderr.txt`; resumo agregado em `...\zmod-validation-summary.json`.
- Nenhum ZPK foi criado, nenhum mod foi instalado, nenhuma ISO ou base/draft/candidate de origem foi alterada.

**Bug no relatório do runner:** a saída real do zmod é construída em `tools/zmod/zmod_tool.cpp` como `a text table, <N> of its <M> rows change a text`. O regex da primeira versão procurou `of <M>` e omitiu a palavra `its`; por isso o resumo exibiu `Linhas verificadas pelo zmod: 0` e não contou tabelas, apesar de `zmod check` efetivamente ter terminado. Corrigir o regex para aceitar exatamente `of its` (ou opcionalmente `of`) e reprocessar os logs existentes, sem repetir `zmod diff`/`zmod check`.

**Próximo diagnóstico necessário:** extrair dos logs existentes somente dados não textuais do erro de placeholder: arquivo/tabela, número da linha, ID e sequências de conversão esperada/encontrada (por exemplo, `%d`/`%s` representados como `d`/`s`). Não mostrar nem solicitar o texto real nem enviar log completo. A implementação `engine/convert/zgc_text_table.cpp::text_conversions` confirma que essas assinaturas são apenas os especificadores `d i o u x X e E f F g G a A c s p n` encontrados em bytes; a mensagem é gerada em `games/x1/convert/x1_text_forms.cpp::text_import`. Determinar o ID com discrepância antes de alterar/omitir qualquer linha.

Status: 759 linhas não podem ser declaradas aprovadas enquanto a linha recusada não for resolvida; não remover validação, não liberar placeholders incompatíveis nem fazer pack/instalação. A contagem 0 exibida pelo runner não é uma contagem real de processamento, é apenas regex defeituoso. Nenhum dado do jogo foi anexado/commitado. Esta documentação é somente no fork, branch `work/ptbr-compat`; sem mudança em `main`/upstream, merge, rebase, force-push ou release.

### 29/12/2026 — atualização upstream 0.5.0, sincronização de áudio/frame e validação ZMOD

#### Estado do upstream e das branches
- A release mais recente conferida é **0.5.0**, publicada em 28/12/2026. O upstream `main` avançou até `36d4621eeec54cf9d8a057357b28b51fb1963529` em 29/12/2026.
- A branch `work/ptbr-compat` foi comparada com a `main` do fork: **603 commits à frente e 0 atrás no checkpoint do HEAD de código** `a1d6a47d66e2dfca24b9a3e1d926f6954ed63ba3`. Commits posteriores de manutenção deste handoff são apenas documentais; consulte o GitHub para a contagem atualizada antes do próximo bloco. A `main` do fork continua em `edad942ec37448c0740d9e282a8aaea24f88583e`.
- A auditoria dos arquivos relevantes confirmou que as correções da release 0.5.0 para leitura de entradas de archive além dos limites do bloco/disco e para buffers de texto maiores do Episode I já estavam presentes no fork, com os arquivos centrais comparados byte a byte com o upstream. O `games/x1/convert/x1_convert.cpp` mantém diferenças próprias do bridge/compatibilidade e não foi sobrescrito.
- Não foram portadas alterações exclusivas de Episode II/III nem conteúdo fora do escopo ativo.

#### Alterações upstream portadas
- Commit do fork `e315b73a4419370c5254bbb75161d0a986c8c2ad` — `Port upstream X1 audio clock and frame pacing fixes`, filho do HEAD anterior `4ec41a63d6ab938f2054f2830c363a9b5a92bdd0`.
- Portadas as correções compartilhadas de `8cb66b8a6c9fdcda2d07972ad38d2436598b5c48` e `36d4621eeec54cf9d8a057357b28b51fb1963529`: relógio de áudio separado do período de tela nativo; sincronização da linha temporal de voz com o vídeo em streams PCM/VAG do Episode I; contabilização de frames atrasados; preservação exata do resto fracionário do phase para impedir drift entre taxas de renderização. Foram incluídos os testes de regressão upstream `test_zrt` e `test_zstep`.
- Arquivos portados/ajustados: `base/runtime/zstep.cpp`, `tests/test_zstep.cpp`, `games/x1/include/main/xgl_thread.h`, `games/x1/src/main/xgl_render.c`, `games/x1/src/main/xgl_thread.c`, `games/x1/src/main/xgl_sound.c`, `base/runtime/zrt.cpp`, `base/include/zohar/zrt.h`, `tests/test_zrt.cpp`, `app/session.cpp` e `app/settings/display.cpp`.
- Em `app/session.cpp`, foi preservada a lógica local customizada de entrada do overlay de depuração; somente a inicialização do período nativo do console foi acrescentada. Em `app/settings/display.cpp`, foi acrescentada a atualização do período nativo para o relógio de áudio.
- Commit `90e759631fe38cf9c367421e96fd429622b13bf0` — `Run frame and audio clock regressions in CI`: adicionou `test_zstep` e `test_zrt` ao filtro CTest do workflow. Esses testes já existiam no CMake, mas não eram executados pelo filtro.
- Commit `a1d6a47d66e2dfca24b9a3e1d926f6954ed63ba3` — `Align fork version with upstream 0.5.0`: atualizou somente a versão do projeto no `CMakeLists.txt` de 0.4.3 para 0.5.0. Isso não publica uma release.
- Nenhuma alteração foi feita em `OpokXeno/project-zohar`, na `main` do fork, na ISO ou nos dados locais do jogo. Sem merge, rebase, force-push ou release.

#### GitHub Actions — estado confirmado ao registrar
- A execução anterior `52296191702`, do commit de código `66892be6f479824ce741fe9594d08af8d52d9feb`, terminou `success` em Linux e Windows; os testes Python de bridge/read-back/inventário, os checks de PowerShell 5.1 no Windows, configure, build, testes sintéticos de conversão e criação do artefato terminaram com sucesso; job `release` = `skipped`. Essa execução é anterior às mudanças de relógio/áudio e não as valida.
- Execução `52654523104`, iniciada para o commit `e315b73a4419370c5254bbb75161d0a986c8c2ad`, foi cancelada após nova atualização da CI.
- Execução `52654730046`, para `90e759631fe38cf9c367421e96fd429622b13bf0`, foi cancelada quando a atualização de versão iniciou uma execução nova.
- Execução `52654847493`, para o HEAD de código `a1d6a47d66e2dfca24b9a3e1d926f6954ed63ba3` (versão 0.5.0 e filtro CTest atualizado), está `in_progress` nos dois jobs Linux e Windows. No último exame, os jobs já haviam iniciado, mas as etapas Build e Test synthetic disc converters ainda estavam pendentes. **Não há ainda resultado confirmado de build/CTest para esse HEAD.**
- Os commits posteriores de atualização do handoff nesta sessão alteram somente `PROJECT_HANDOFF.md` e são ignorados pelo filtro `paths-ignore`; o HEAD de código avaliado pela execução continua sendo `a1d6a47...`.
- Nenhum artefato foi publicado como release.

#### Validação local do mod candidato — resultado mais recente do usuário
- `zmod diff` terminou com exit code 0; auditoria do mod confirmou seis tabelas e 760 linhas alteradas.
- `zmod check` terminou com **1 erro, 0 conflitos e 0 mods ativos**. Único erro: `text/battle.csv`, linha 262, ID `eth_name_increases_rare_item_acquisition_rate10_format2`; conversões encontradas = `a`, conversões esperadas = vazio. O texto traduzido não foi mostrado nem enviado.
- O diagnóstico redigido do usuário reportou 0 tabelas porque seu regex esperava que a linha começasse em `text/`; o código de `zmod_tool.cpp` imprime cada resumo com prefixo literal `note: `. Portanto, essa contagem 0 é falha de extração do relatório, não evidência de zero tabelas processadas. Para reler os logs existentes, o padrão deve aceitar `note:\s*` antes de `text/`; não repetir `zmod diff`/ `zmod check` apenas para corrigir o parser.
- `zgc::text_conversions` detecta especificadores printf válidos incluindo `a` (conversão hexadecimal de ponto flutuante). A diferença encontrada pode ser um `%a` presente nos bytes importados, mas ainda não foi provado se é um placeholder real ou um sinal de porcentagem literal no texto PT-BR. Não duplicar `%`, remover a linha, ignorar a recusa ou enfraquecer o validador sem diagnóstico da origem.
- O candidato local continua em `D:\Zohar-LocalExport-Reports\x1-zmod-candidate-validation-20261229-193502-7a1cbc1b\candidate-mod\`; os logs permanecem em sua subpasta `logs`. Nenhum .zpk foi criado/instalado. As 760 linhas ainda não estão aprovadas como mod.

#### Próxima ordem exata
1. Confirmar o run mais recente para o HEAD após o bump 0.5.0; verificar que `test_zstep` e `test_zrt` foram efetivamente executados, além de build/testes e pacote Windows. Inspecionar qualquer falha antes de declarar aprovação.
2. Reprocessar apenas `zmod-check.stdout.txt`/ `stderr.txt` com um parser que aceite o prefixo `note: `; não repetir as duas operações do zmod.
3. Fazer uma inspeção local metadata-only do registro recusado, preservando o conteúdo de tradução fora do console e do GitHub, para localizar o byte/posição que gera a conversão `a` e confirmar sua semântica. Só então decidir a correção compatível e executar novamente a validação local.
4. Não gerar/instalar o .zpk enquanto houver erro. Depois, voltar à cobertura restante de cenas/dados, fontes/glyphs e imagens/texturas do Episode I conforme a ordem das seções 8 e 9.

### 29/12/2026 — validação CI 0.5.0 aprovada e diagnóstico redigido dos 760 candidatos

#### Resultado real do GitHub Actions
A execução `52654847493`, no commit de código `a1d6a47d66e2dfca24b9a3e1d926f6954ed63ba3`, terminou com sucesso:
- Job `windows-x86_64`: configure, build, CTest, geração de archive e upload do artefato concluídos com `success`.
- CTest Windows: 20 testes selecionados; **18 passaram, 2 foram skipped e 0 falharam**. `test_zrt` passou (2,30 s) e `test_zstep` passou (0,01 s). Os skips foram `test_text_forms` e `test_zr_image_replace_default`, dependentes de dados/fixtures ausentes no runner hospedado.
- Job `linux-x86_64` complementar: configure/build/CTest/archive/upload concluídos com `success`; 24 testes selecionados, **21 passaram, 3 foram skipped e 0 falharam**. `test_zrt` e `test_zstep` passaram. Skips: `test_text_forms`, `test_zr_image_replace_default` e `test_x2_render`.
- Artefato Windows Actions: `zohar-windows-x86_64`, ID `18201099231`, tamanho 33.086.753 bytes, SHA-256 do ZIP enviado `afcd0ab8b6354091f35244bc01289e6796aec774064205ce90f4fe27e41540ac`. Link: https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/52654847493/artifacts/18201099231
- Artefato Linux Actions: ID `18201569490`; apenas resultado complementar da CI, não é alvo de distribuição deste fork.
- Job `release`: `skipped`. Nenhuma GitHub Release pública foi criada.
- Os testes de relógio recém-incluídos foram realmente executados e aprovados em ambos os jobs. Isso valida o porte de sincronização/precisão nos testes automatizados, não substitui um teste de sessão real no PC do usuário.

#### Novo diagnóstico local do ZMOD fornecido pelo usuário
O usuário executou `ProjectZohar-Zmod-Placeholder-Redacted-Diagnostic.ps1` em Windows PowerShell 5.1 e confirmou:
| Tabela | Linhas alteradas | Linhas totais |
|---|---:|---:|
| `text/agws-game.csv` | 2 | 2 |
| `text/battle.csv` | 497 | 497 |
| `text/card-game.csv` | 8 | 8 |
| `text/casino.csv` | 8 | 8 |
| `text/menus.csv` | 238 | 238 |
| `text/title-and-terminal.csv` | 7 | 7 |
| **Total** | **760** | **760** |

O relatório agora reconhece corretamente as seis notas `note:` do ZMOD e confirma que o candidato possui as seis tabelas e 760 linhas alteradas. O resultado do `zmod check` permanece: **1 erro, 0 conflitos, 0 mods ativos**. O único erro continua em `text/battle.csv`, linha 262, ID `eth_name_increases_rare_item_acquisition_rate10_format2`, com conversão encontrada `a` e esperada vazia.

Metadados redigidos adicionais do registro recusado:
- Campo decodificado: 44 bytes.
- Byte `%` localizado no offset 13.
- O parser de conversões reconhece `a` a partir desse offset; não foi exibida nenhuma string da tradução.
- `zgc::text_conversions` trata espaço como flag printf válida antes do especificador. Portanto, uma sequência como percentual + espaço + letra `a` em texto corrido PT-BR poderia ser interpretada como `% a`; isso é uma hipótese técnica plausível, não confirmação. O diagnóstico atual não informou os bytes adjacentes suficientes para provar a presença do espaço. Não modificar a linha nem o parser global até confirmar a sequência local de bytes e o uso do campo pelo jogo.
- O relatório foi salvo localmente em `D:\\Zohar-LocalExport-Reports\\x1-zmod-candidate-validation-20261229-193502-7a1cbc1b\\logs\\zmod-placeholder-redacted-diagnostic.txt`. O script foi somente leitura; não repetiu `zmod diff/check`, não produziu ZPK e não instalou o mod.

#### O que isso comprova — e o que ainda não comprova
- O caminho de extração/read-back/bridge/adaptador realmente produziu **760 overrides candidatos** a partir de seis famílias de texto do Episode I; os campos protegidos do CSV foram validados antes, e o `zmod diff` gerou o candidato.
- As 760 alterações não são 760 textos independentes nem a cobertura total do jogo. No mapeamento anterior, as 1.423 associações se dividem em 760 importadas, 449 inalteradas e 214 recusadas por flags hide/lock, seis divergências de referência e um read-back ausente; 26 associações estruturais adicionais continuam ambíguas/excluídas.
- O `zmod check` não está aprovado enquanto existir o erro. Não há ZPK, instalação do mod ou sessão de jogo com esses 760 overrides. O jogo já havia sido convertido e iniciado anteriormente, mostrando parte da tradução, mas isso não valida este candidato.
- A cobertura restante de cenas/tabelas de dados, fontes/glyphs e imagens/texturas ainda não foi fechada. O inventário bruto anterior é triagem e não permite calcular uma porcentagem exata de todo o conteúdo PT-BR da ISO.
- Não declarar o projeto concluído nem inferir cobertura global de 100% a partir do sucesso da CI ou dos 760 registros.

#### Próxima ordem de trabalho
1. Investigar localmente os bytes adjacentes ao offset 13 do registro recusado, sem exibir a string: confirmar se o byte após `%` é espaço e identificar o offset do `a`; consultar também o caminho runtime da chave para saber se a string é formatada por printf. Se for percentual literal em texto corrido, definir uma representação que preserve a saída exibida e a semântica de formatação, com teste específico; não enfraquecer a validação para todas as tabelas.
2. Reexecutar o `zmod check` apenas depois de uma correção fundamentada e confirmar zero erros/conflitos; então gerar o ZPK local, verificar seu conteúdo e instalá-lo somente em um perfil de teste separado.
3. Validar no jogo menus, batalha, cartas, cassino, AGWS e título/terminal cobertos pelas seis tabelas; registrar visualmente/por checklist o que aparece corretamente.
4. Retomar o inventário e a classificação por recurso de cenas, tabelas binárias, fontes/glyphs e imagens/texturas; somente então estimar cobertura global com denominador demonstrável.

**Estimativa de progresso:** não existe ainda denominador confiável de todo o conteúdo PT-BR da ISO; qualquer percentual único seria uma estimativa de engenharia, não uma medição de cobertura. O progresso mensurável e o trabalho pendente estão separados nos itens acima.


### 30/12/2026 — correção do falso placeholder de percentual nas tabelas de Episode I

#### Diagnóstico confirmado
- A chave recusada no candidato, ov01.eth_name_increases_rare_item_acquisition_rate10_format2, pertence à descrição de acessório do programa X1. O fluxo em games/x1/src/ov01/menu.c atribui o texto ao campo de descrição da janela e o envia ao leitor de mensagens; não há formatação printf nesse caminho. Portanto, o sinal de percentual seguido por espaço e texto é literal.
- O parser comum zgc::text_conversions, a validação X1 em games/x1/convert/x1_text_forms.cpp, o gerador tools/port/text_pass.py e o leitor de runtime engine/support/zgs_text.c tratavam espaço como flag válida de printf. Isso fazia o texto literal % a ser reconhecido como conversão a (float hexadecimal).
- Havia ainda um falso positivo equivalente na tabela inglesa original: ov01.eth_name_recovers10_f_max_fhp_when_text, em que 10% of era escrito no cabeçalho de metadados como conversão o.
- A varredura comparativa das sete tabelas originais de X1 (main 685, ov01 1.254, ov02 104, ov10 416, ov11 69, ov12 123 e ssd 2; total **2.653 entradas**) comparou a interpretação anterior com a nova regra. **Exatamente uma entrada teve a assinatura alterada:** ov01.eth_name_recovers10_f_max_fhp_when_text, de o para vazia. Os formatos legítimos restantes mantiveram suas assinaturas; não foi encontrada utilização da flag de espaço nas tabelas de programa X1.
- X2 e X3 preservam explicitamente a regra anterior: o parâmetro de runtime para aceitar a flag de espaço permanece habilitado nessas duas unidades. O ajuste de gramática de geração também é condicionado a G == x1.

#### Alterações implementadas na branch
- Commit f5818af759c6601f60e51f28d810d9e1714ea949 — Fix Episode I literal percentage conversion parsing.
  - Acrescenta overload de zgc::text_conversions(bytes, allow_space_flag); a função sem parâmetro preserva a interpretação antiga.
  - O importador X1 chama a versão com allow_space_flag=false.
  - O gerador de metadados usa, apenas para X1, regex sem a flag de espaço.
  - Corrige no cabeçalho gerado o falso o da entrada original 10% of.
  - Acrescenta regressões para texto literal 10% a, 10% of, %d, %s e preservação da regra antiga por padrão.
- Commit b23342fe660fcdf93adab3823d0c81098c4f06fe — Align X1 runtime text parsing and add percent regression tests.
  - Acrescenta allow_space_flag ao descritor compartilhado de texto; X1 define 0 e X2/X3 definem 1.
  - Ajusta o leitor de runtime zgs_text.c para respeitar a opção por jogo.
  - Adiciona à regressão de runtime test_x1_text uma linha sintética com percentual literal e verifica que ela é montada sem fault e preservada exatamente.
  - Faz test_x1_fixed_text_tables linkar explicitamente o conversor compartilhado.
  - Inclui test_x1_text e text_pass_report no filtro do CTest da CI.
- A execução do projeto e os dados de jogo não foram alterados. A correção é exclusivamente no parsing/validação de texto e nos metadados derivados.

#### CI e limites no momento deste registro
- GitHub Actions run #279, ID 52660081581, iniciado por push do commit b23342fe660fcdf93adab3823d0c81098c4f06fe.
- No instante deste registro, os jobs Windows e Linux estavam em execução: configuração do Windows ainda ativa; configuração Linux aprovada e compilação Linux ativa. **Nenhum resultado de build/CTest desta correção está aprovado ainda.** Atualizar esta seção quando a execução terminar.
- A branch work/ptbr-compat está 610 commits à frente e 0 atrás de main; o SHA de main verificado continua edad942ec37448c0740d9e282a8aaea24f88583e. Nenhuma escrita em main, upstream, merge, rebase ou force-push.

#### Estado do candidato local e próximo gate
- A correção foi fundamentada pelo caminho de exibição e pela varredura das tabelas, mas o candidato local de 760 overrides ainda **não** foi revalidado com o novo executável zmod.exe.
- O candidato original permanece em D:\Zohar-LocalExport-Reports\x1-zmod-candidate-validation-20261229-193502-7a1cbc1b\candidate-mod\; não foi refeito nem alterado remotamente.
- Nenhum .zpk foi criado, instalado ou ativado nesta etapa.
- Depois da CI: obter o executável Windows construído a partir desta branch e executar novamente somente zmod check na pasta de candidato já existente, com perfil de mods ativos vazio. Exigir seis tabelas/760 linhas, zero erros e zero conflitos antes de criar o ZPK.
- Após aprovação do pacote: verificar seu conteúdo, ativá-lo somente em perfil isolado e testar os grupos cobertos (menus, batalha, cartas, cassino, AGWS e título/terminal).
- A documentação do projeto registra que a extração de texto integral de Episode I produz **12.268 linhas em 491 tabelas**. Esse é o universo maior a inventariar/classificar depois do primeiro pacote; não deve ser confundido com as 2.653 entradas das sete tabelas de programa ou usado isoladamente como percentual de tradução.


### 30/12/2026 — ajuste da seleção CTest após a primeira execução da correção de percentuais

- A execução #279 / run ID 52660081581 para o código b23342fe660fcdf93adab3823d0c81098c4f06fe concluiu FAILURE em ambos os jobs somente porque o filtro CTest incluía text_pass_report. O relatório já continha uma string literal undecided (8315 literais, 1 undecided) e retorna exit 1 quando existe qualquer uma. A rotina percorre games/x1/src e seus headers incluídos; os arquivos da correção de conversões não pertencem a essa árvore. A execução anterior #277 (antes da inclusão no filtro) havia passado.
- A compilação do código foi SUCCESS nos dois sistemas. Os testes que cobrem diretamente a correção também passaram: Linux test_x1_fixed_text_tables e test_x1_text; Windows test_x1_fixed_text_tables. test_zrt e test_zstep também passaram. Outros testes selecionados passaram; alguns que dependem de dados locais/fixtures foram skipped. O relatório geral text_pass_report não é evidência de falha na alteração e não será mascarado ou alterado: simplesmente não deve ser usado como gate desta correção.
- Commit 27f2823671520573c65e0e85642c3be5f9f2d733 — ci: test X1 literal percentage parsing directly.
  - Retirou apenas text_pass_report do filtro de CTest da CI (continua registrado como teste geral do projeto).
  - Adicionou tests/test_x1_text_pass_conversions.py, com oito casos para 10% a, 10% of, %a, %d, %s, %%, a flag de espaço no X1 e preservação da flag em X2/X3.
  - Registrou o novo teste em tests/CMakeLists.txt e incluiu-o no filtro do workflow.
- Nova execução #280 / run ID 52661714308, HEAD 27f2823671520573c65e0e85642c3be5f9f2d733: em execução quando registrado. Linux já passou da configuração e está compilando; Windows ainda está na configuração. Aguardar build e CTest antes de declarar CI aprovada.
- Não houve alteração no código de produção entre #279 e #280. A única mudança é o teste Python direcionado e a seleção de CTest; os dois testes C++ relevantes já passaram na primeira execução.


### 30/12/2026 — CI #280 aprovada e pacote Windows pronto para revalidar o candidato local

#### CI final
- Execução GitHub Actions **#280**, run ID **52661714308**, código avaliado **27f2823671520573c65e0e85642c3be5f9f2d733**, conclusão **success** em 30/12/2026.
- Windows x86_64: build success; CTest **18 passed, 3 skipped, 0 failed** (21 selecionados). Skips por ausência de dados/fixtures no runner: test_x1_battle_sound_data, test_text_forms, test_zr_image_replace_default.
- Linux x86_64: build success; CTest **22 passed, 4 skipped, 0 failed** (26 selecionados). Skips: test_x1_battle_sound_data, test_text_forms, test_zr_image_replace_default, test_x2_render.
- A regressão nova test_x1_text_pass_conversions passou nos dois sistemas. test_x1_fixed_text_tables, test_zrt, test_zstep, test_zv_filter, test_x1_archive, test_zmod_tool, package_archive e legal_scan_archive passaram nos dois runners. test_x1_text e test_x1_text_overflow passaram no Linux; o test de runtime test_x1_text não é selecionado no Windows porque usa os wrappers de linker indisponíveis no MSVC.
- Job release = **skipped**. A aprovação é CI de código/build/teste; não é aprovação do candidato PT-BR nem teste visual no jogo.

#### Artefato Windows inspecionado
- Artifact GitHub Actions: zohar-windows-x86_64, ID 18204203965, 33.086.978 bytes, SHA-256 13fa044f6701736197932da9f3fd6fcbc277f32c6f81d721c998815694d987ca. É o artefato da run #280, não uma release publicada.
- O artifact contém o ZIP Windows zohar-0.5.0-windows-x86_64.zip, 33.161.419 bytes, SHA-256 6d9c7fa437b308d24dfd2b7d5184a27cfe05afffbb53bf0cd2a2f9193baf62d0.
- Conteúdo conferido: zmod.exe é PE32+ console x86-64, 9.184.768 bytes, SHA-256 4b5dcccb7d1a791a6ab19dd12a9004e45639e9b3205c0886aa3fdda4d6179d0e; x1.project.zpk, 46.855 bytes, SHA-256 622bef71e698e761c99670654888ceaadbd6af54c6f241e14f08db5e71665a24. Os dois hashes são verificados pelo runner local.
- O executável não foi executado neste ambiente Linux. Ainda depende do Windows local para usar os packs de jogo já instalados pelo usuário.

#### Runner local preparado (não executado ainda)
- Script PowerShell 5.1 criado como artefato local: executar-validacao-x1-ci280.ps1, SHA-256 dd384ce5b5138b8aaf8e0097dca6314562b6e6c32259357ae99032f17aefd663.
- Bundle de validação preparado: x1-zmod-ci280-validation-bundle.zip, 33.383.534 bytes, 93 entradas, SHA-256 b352c93314f5251641f3f91d4ffd4dd3098c68701a48913cf9534067a0447f97. O bundle contém o diretório Zohar-CI280/, o app build completo, o runner e LEIA-ME.txt.
- Depois de extrair o bundle diretamente em D:\, executar em Windows PowerShell 5.1:
  
      Set-ExecutionPolicy -Scope Process Bypass
      & 'D:\Zohar-CI280\executar-validacao-x1-ci280.ps1'

- O runner verifica os SHA-256 do zmod.exe e do x1.project.zpk, confirma que candidate-mod contém exatamente mod.toml e os seis CSVs esperados, cria uma pasta separada de mods ativos vazia e executa somente zmod check.
- O runner mantém a raiz de dados Zohar padrão do Windows (não passa --data-dir nem --pack), como nas validações locais anteriores; informa --project-pack explicitamente apontando para o pack do build CI #280 e usa --mods-folder isolado.
- PASS exige as contagens exatas já medidas: agws-game.csv 2, battle.csv 497, card-game.csv 8, casino.csv 8, menus.csv 238, title-and-terminal.csv 7; total **6 tabelas / 760 linhas / 0 erros / 0 conflitos / 0 mods ativos**. O resumo local redige detalhes de erro para nunca incluir texto traduzido.
- Logs e JSON sumarizado são escritos numa pasta nova em D:\Zohar-LocalExport-Reports\x1-zmod-ci280-validation-<timestamp>\. O candidato-fonte, a ISO e os packs existentes não são alterados.
- **Limite explícito:** o script auxiliar foi criado e inspecionado, mas não foi executado nesta sessão em Windows PowerShell 5.1. O usuário ainda precisa executá-lo localmente com os dados de jogo instalados para concluir a verificação ZMOD.
- O runner não chama zmod pack, não gera ZPK, não instala nem ativa o mod. Não usar o pacote/test build como release geral.

#### Próximo gate obrigatório
1. O usuário executa o runner acima e fornece somente o resumo terminal ou zmod-validation-summary.json (sem compartilhar logs completos nem strings).
2. Se e somente se o resultado for 6/760/0/0/0, criar o ZPK local e verificar seu conteúdo. Caso haja erro, corrigir a causa precisa e repetir apenas o gate necessário.
3. Depois, instalar o mod somente num perfil de teste isolado e verificar visualmente menus, batalha, cartas, cassino, AGWS e título/terminal.
4. Só então ampliar a tradução para as outras fontes de texto/cenas, além de recursos binários, fontes/glyphs e assets.

A branch work/ptbr-compat continua separada: comparação no registro mostrou 613 commits à frente e 0 atrás; fork main permanece edad942ec37448c0740d9e282a8aaea24f88583e. Nenhuma release, alteração em upstream, alteração em main, merge, rebase ou force-push.


### 31/12/2026 — correção de neblina X1 aprovada; pausa do gate manual ZMOD e catálogo de mensagens Think

#### Decisão operacional: não bloquear desenvolvimento com validação manual
- O usuário pediu explicitamente interromper as tentativas de baixar/extrair artefatos e validar o candidato local via PowerShell/token. O fluxo exigiu token GitHub, apresentou falhas de colagem/CRLF e terminou em HTTP 401 antes de baixar o artefato.
- O procedimento manual fica **pausado e fora do caminho crítico de desenvolvimento**. Não pedir novos tokens, reexecutar o mesmo runner ou solicitar ZIPs para continuar trabalho de código.
- O script removeu seus temporários; os resumos locais indicaram que candidato, ISO, packs e dados Zohar não foram alterados. Nenhum ZPK foi criado ou instalado.
- A pausa não aprova o candidato: as 760 alterações em seis tabelas continuam aguardando validação ZMOD local. Isso será retomado apenas quando houver um caminho de validação mais simples e sem repetir a fricção de autenticação. A pendência não impede continuar desenvolvimento e cobertura do Episode I.

#### Upstream X1 — correção de neblina portada
- O upstream `OpokXeno/project-zohar` avançou em `main` até `d51117269e85bcfdfbbbd9f73504bc5afd44dcb9` (versionamento no código 0.5.1). A comparação mostrou 40 commits/219 arquivos de diferença em relação ao ponto de referência; **não** foi feito merge/sync integral.
- A auditoria confirmou que as correções de limites de texto/buffers e leitura de arquivo de archive além do limite do bloco já estavam presentes no fork nos arquivos centrais comparados. Não houve necessidade de sobrescrevê-los.
- Commit do fork **`1aa774a032e2fd001d87daf67de61c4e36ccce34`** — `x1: reset global fog before logic ticks and battle entry`.
  - `games/x1/src/main/game.c`: limpa o estado de neblina global depois de uma peça de frame sem tick e imediatamente antes do próximo `x1_FieldStepTick()`, evitando que a atualização da câmera da peça anterior contamine a lógica seguinte.
  - `games/x1/src/ov01/entry_first_init.c`: limpa neblina global ao entrar no estágio de batalha, depois do corte de câmera.
  - `tests/test_x1_battle_start.c`: simula a neblina branca de campo ainda ativa na entrada da batalha e verifica que não vaza durante a batalha.
  - `.github/workflows/ci.yml`: inclui `test_x1_battle_start` no filtro CTest.
- GitHub Actions **#281**, run ID **52944212769**, head `1aa774a032e2fd001d87daf67de61c4e36ccce34`: conclusão **success**.
  - Windows x86_64: build success; CTest 18 passed, 3 skipped, 0 failed (21 selecionados).
  - Linux x86_64: build success; CTest 22 passed, 5 skipped, 0 failed (27 selecionados).
  - No Linux, `test_x1_battle_start` foi compilado, mas retornou o skip 77 porque os packs de jogo não estão disponíveis no runner hospedado. No Windows esse teste não entrou na seleção efetiva (target dependente dos wrappers/fixtures específicos de teste); build e CTest não falharam.
  - Job de release não publicou release. A CI valida compilação e testes sintéticos; não constitui teste de batalha real com a ISO local.

#### Nova saída de auditoria para mensagens de batalha Think
- A documentação do formato confirma que `data\\yamamoto\\think\\thinkNNN.bin` contém os monster sets, scripts de IA/câmera e mensagens do Think; esses arquivos são recursos binários substituídos inteiros em mods, não tabelas CSV comuns.
- O runtime já reporta as mensagens abertas pela instrução Think `MSG`; o relatório de batalha mantém textos únicos observados por batalha. O limite atual do relatório é 24 textos únicos por batalha, cada um em slot de 240 bytes (até 239 bytes de conteúdo). Isso não equivale a todas as strings literais nem a todos os caminhos condicionais não executados.
- `tools/sweep/x1_battle_sweep.py` já percorre as definições de batalha dos 100 arquivos Think e produz `results.jsonl`. O novo catálogo usa esses relatórios de execução reais — não decodifica bytes desconhecidos nem inventa traduções.
- Commit do fork **`6a8f691d3072fde43f92d7a1e2cf492132dd7f38`** — `tools: export observed X1 battle messages for translation audit`.
  - Acrescenta `tools/sweep/x1_battle_texts.py` e a saída `battle-texts.csv` no battle sweep.
  - Cada linha identifica a batalha `think.set`, think, set, mapa de campo, estágio de batalha, resultado, índice do texto, quantidade de textos únicos, quantidade total de eventos de mensagem e o texto realmente observado.
  - O mesmo texto visto em batalhas diferentes permanece em linhas separadas para manter proveniência. Textos repetidos dentro de uma batalha permanecem deduplicados conforme o relatório de runtime.
  - O arquivo local é produzido pelo sweep/relatório; nenhum texto de jogo foi incluído no repositório.
  - Teste sintético `tools/sweep/test_x1_battle_texts.py`: verifica ordem, origem por batalha, texto com vírgula/quebra de linha, textos repetidos em batalhas diferentes e CSV sem mensagens. O teste passou em execução isolada durante o desenvolvimento.
  - A nova verificação foi adicionada à CI; não declara os 93 arquivos Think traduzidos nem substitui a comparação de conteúdo da ISO.
- GitHub Actions **#282**, run ID **52945834773**, head `6a8f691d3072fde43f92d7a1e2cf492132dd7f38`: estava `in_progress` no momento deste registro. Confirmar seu resultado antes de declarar aprovada a nova saída do catálogo.

#### Estado e próxima ordem
1. Confirmar CI #282, incluindo execução do novo teste Python do catálogo e CTest/build em Windows/Linux. Corrigir eventuais falhas sem remover gates.
2. Usar `battle-texts.csv` gerado pelo battle sweep sobre os dados do usuário quando houver uma forma direta de executar o sweep, para identificar mensagens de batalha efetivamente exibidas e rastrear cada uma ao respectivo Think/monster set. Não solicitar neste momento uploads de ZIP ou nova validação por token.
3. Auditar os 93 caminhos `data\\yamamoto\\think\\thinkNNN.bin` que apareceram no inventário local de recursos diferentes: distinguir texto de batalha de alterações de script/IA e confirmar se o fluxo atual do pack já preserva esses binários da ISO traduzida. Não substituir arquivos inteiros até provar que a diferença é necessária e segura.
4. Retomar as demais famílias de texto/dados e assets de Episode I pela ordem do inventário, sem afirmar uma porcentagem global sem denominador demonstrável. O inventário de 12.268 linhas/491 tabelas continua sendo uma triagem ampla, não o total comprovado de strings PT-BR.
5. Antes de gerar/instalar o ZPK final, voltar ao gate ZMOD de 760 overrides por um caminho confiável e mais simples; até lá o candidato permanece não aprovado.

#### Integridade do fork
- Branch `work/ptbr-compat` após o commit 6a8: **616 commits à frente e 0 atrás** da `main` do fork, cujo SHA verificado continua `edad942ec37448c0740d9e282a8aaea24f88583e`.
- Nenhuma escrita em `main`, nenhum merge/rebase/force-push, nenhuma alteração em `OpokXeno/project-zohar`, nenhuma release ou publicação no catálogo.
- Nenhuma alteração na ISO, no candidato local, nos packs existentes ou nos dados do usuário.

### 31/12/2026 — catálogo de mensagens Think protegido contra perda silenciosa; preservação no main.zpk comprovada no código

#### Catálogo de mensagens realmente exibidas
- CI #282, run ID 52945834773, head `6a8f691d3072fde43f92d7a1e2cf492132dd7f38`: **success** em Windows x86_64 e Linux x86_64. Em ambos, a etapa Python `Test X1 battle text catalogue`, Build e `Test synthetic disc converters` passaram. Release permaneceu skipped.
- O catálogo `battle-texts.csv` registra somente mensagens Think que a execução de batalha realmente abriu. Não enumera strings literais de caminhos condicionais que a execução não percorreu.
- O relatório anterior guardava até 24 mensagens únicas por batalha, com prévia máxima de 239 bytes, mas não informava quando ultrapassava esses limites. Isso podia esconder perda por truncamento ou saturação.
- Commit `27b242f284ca038fe9cd2f0febb299a97177f0dd` — amplia `games/x1/port/x1_battle_report.c`:
  - Calcula hash e comprimento do texto completo antes de guardá-lo, para não confundir mensagens longas que compartilham o mesmo prefixo armazenado.
  - Continua guardando até 24 prévias por batalha, mas mede o comprimento em bytes original e marca cada texto truncado.
  - Registra `texts_truncated` (quantidade de textos únicos armazenados com prévia truncada) e `text_events_dropped` (eventos de mensagem que não puderam ser registrados depois de esgotar o limite de textos únicos; eventos repetidos nessa condição também contam).
  - Serializa `text_byte_lengths` e `text_truncated_flags` paralelamente à lista `texts`.
- A saída `battle-texts.csv` agora inclui tamanho em bytes, flag de truncamento, eventos não registrados e o estado `report_storage_complete`.
- A função gera também `battle-texts-summary.csv`, uma linha por batalha executada, inclusive execuções sem relatório, com contagens, resultado e status da captura. Valores `unknown` identificam relatórios antigos sem os metadados novos. `yes`/ `no` se referem somente à capacidade de armazenamento do relatório, não à cobertura de todos os caminhos condicionais do jogo.
- O teste Python foi ampliado para cobrir caminhos `pathlib.Path` e strings, vírgulas/quebras de linha, textos repetidos em batalhas diferentes, mensagem longa truncada, eventos perdidos pelo limite, relatório antigo sem metadados e execução sem relatório.
- CI #283 / run ID 52947506374 falhou na etapa Python por uma incompatibilidade concreta: o teste passava `pathlib.Path`, e o helper usava `path.lower()`. O log apontou `AttributeError: 'PosixPath' object has no attribute 'lower'`; não houve falha de compilação C.
- Commit `deb192c0c1fd106cbcafe81cdcf5974fb6fd8370` corrige a entrada com `os.fspath` e cria o caminho do relatório-companheiro com `os.path.splitext`.
- CI #284 (head deb192...) foi cancelada pela nova alteração de teste antes de concluir. Não contar como aprovação.
- Commit `49f291c2afdd7f56d10f15969e374d45de418792` — adiciona regressão ao `tests/test_x1_convert.cpp`, incluindo `data\\yamamoto\\think\\think001.bin` no disco sintético e verificando que o arquivo lógico é lido byte a byte do `main.zpk`. Ajusta as contagens do cenário de conversão/resume para o novo sétimo arquivo.
- CI #285, run ID 52947949373, avalia o HEAD atual `49f291c2afdd7f56d10f15969e374d45de418792`; estava pending quando este registro foi escrito. Confirmar antes de declarar a regressão aprovada.

#### Preservação dos 93 recursos Think na conversão
- Revisão estática de `games/x1/convert/x1_convert.cpp`, função `convert_main_pack`, e de `docs/x1/conversion.md` confirma:
  1. Os três `ArchiveGroup` são abertos.
  2. O conversor percorre todos os `ArchiveFile` de cada grupo, sem filtro de caminho que exclua `data\\yamamoto\\think\\`.
  3. Recursos sem flag de compressão são escritos com seu caminho original e bytes lidos do disco.
  4. Recursos marcados como packed passam pela mesma decisão do leitor original: ARX válido é expandido para os bytes lógicos; payload que falha o teste de cabeçalho/flags é preservado no formato armazenado.
  5. O pack é verificado e o runtime lê esses recursos do `main.zpk`.
- Portanto, não há evidência para criar overrides/mods redundantes dos 93 Think binários apenas porque seus bytes diferem entre as ISOs. A conversão já leva os dados lógicos da ISO de origem ao `main.zpk`; o novo teste sintético prova especificamente o caminho de um Think raw não comprimido quando a CI #285 passar.
- Limite: a inspeção aqui é da implementação e do teste sintético. Não abrimos o `main.zpk` real do usuário nesta sessão nem comparamos os 93 arquivos locais individualmente. A validação local desses payloads permanece desnecessária para decidir criar um mod de substituição em lote; primeiro deve-se usar o pack já convertido e catalogar o que o runtime realmente mostra.

#### Próxima ordem
1. Confirmar CI #285: novo helper Python, build Windows/Linux, teste de conversão com Think e os testes sintéticos selecionados.
2. Se aprovada, preparar uma execução local simples do battle sweep sobre o `main.zpk` já convertido pelo usuário, priorizando `--story` para catalogar as batalhas alcançáveis durante a campanha. O resultado esperado são `battle-texts.csv` e `battle-texts-summary.csv`; não pedir ZIP de 168 MB, upload das ISOs ou token GitHub.
3. Conferir o estado de armazenamento de cada linha e comparar as mensagens realmente observadas com a origem da tradução. Só desenhar um importador/relayout de Think se a evidência mostrar que algum texto PT-BR necessário não chega corretamente do pack ao runtime.
4. Retomar outras famílias PT-BR de Episode I depois de catalogar as mensagens Think e confirmar o alcance do conteúdo já preservado automaticamente.
5. Manter o gate manual do candidato ZMOD de 760 overrides pausado, fora do caminho crítico, até existir um procedimento simples que não repita a fricção anterior.

#### Integridade do fork
- HEAD de código no momento do registro: `49f291c2afdd7f56d10f15969e374d45de418792`.
- Branch `work/ptbr-compat`: 620 commits à frente e 0 atrás da `main` do fork; `main` continua em `edad942ec37448c0740d9e282a8aaea24f88583e`.
- Nenhuma escrita em `main`, upstream, merge, rebase, force-push, release ou publicação no catálogo. Nenhuma ISO, pack real ou dado do usuário foi enviado ao repositório.

### 31/12/2026 — CI #288 aprovada; kit autônomo para catálogo das mensagens Think

#### CI #288 — confirmação de código e conversão
- GitHub Actions run **#288**, ID **52950286393**, HEAD avaliado `6b58e36ac77fb3642641198b078d079cf6c1a911`: **success** em Windows x86_64 e Linux x86_64.
- Nos dois runners: Configure, Build e Test synthetic disc converters terminaram com sucesso. Job release = skipped; nenhuma release pública foi criada.
- O conjunto inclui o teste de conversão `test_x1_convert` com um recurso raw sintético em `data\\yamamoto\\think\\think001.bin`; a leitura de volta do `main.zpk` foi comparada byte a byte com o payload de entrada.
- A CI também validou a correção do terminador NUL do relatório, a regressão de neblina na entrada/logic tick de batalha e as duas correções recentes do bridge MAIN para distinguir as células Quit de loja pelo dono real do ponteiro.
- Commits do usuário preservados:
  - `11af18a03cab53de26b1e42c14c91c0996ddcbf8` — override de endereço para `menu_shop_quit_text_2`, com evidência dos slots 3/7 do array `msg00_1_0036DB30`.
  - `6b58e36ac77fb3642641198b078d079cf6c1a911` — regressão que verifica alias `msg00.1` → `msg00_1_0036DB30`, índice 3 e método `elf-address+pointer-index`.
- CI #286/run 52948206646 falhou nos dois builds por uma constante de caractere multibyte no NUL terminador do texto do relatório. Commit `961c90776d74aa8259ce7ac04b35ab2303def8bf` corrigiu a linha para `'\\0'`. CI #287/run 52949134603 foi cancelada pela chegada dos dois commits de bridge; não foi contada como aprovação. A #288 é a primeira execução completa aprovada após a correção.

#### Relatório Think com bytes preservados
- A representação JSON do escritor `zreport` mapeia cada byte do texto original para o code point U+00XX. O CSV não deve presumir UTF-8 nem uma codepage específica.
- `tools/sweep/x1_battle_texts.py` amplia `battle-texts.csv` com `text_preview_bytes`, `text_preview_hex` e `text_preview_base64`. O campo de texto legível é um carrier Latin-1 reversível; HEX/Base64 recuperam exatamente os bytes da prévia. Se houver corte, `text_bytes` informa o tamanho integral e os campos de bytes representam apenas a prévia armazenada.
- `tests/test_x1_battle_texts.py` adiciona bytes sintéticos altos e de controle (incluindo newline) para verificar que a conversão HEX/Base64 é reversível, além das regressões de multiline, truncamento, eventos perdidos, relatórios antigos e batalhas sem relatório.
- O limite de captura do runtime continua explícito: até 24 textos únicos por batalha, prévia de até 239 bytes. `texts_truncated`, `text_events_dropped` e `report_storage_complete` impedem tratar uma amostra parcial como completa.

#### Kit local simplificado — próximo gate de runtime
- Foi acrescentado `--zscript` à CLI do sweep, com fallback Windows para `zscript.exe`, para permitir que o pacote autocontido passe o executável da ferramenta explicitamente.
- `--no-captures` omite os argumentos de gravação de PNG e as folhas de contato, mas **não desativa a renderização do jogo**. Os relatórios de batalha e as mensagens capturadas continuam ativos.
- Novo runner `tools/sweep/Run-X1BattleTextSweep.ps1`, compatível com Windows PowerShell 5.1:
  - usa por padrão o pack existente `%APPDATA%\\zohar\\data\\x1\\main.zpk` em modo somente leitura;
  - executa somente as batalhas alcançáveis pela história (`--story`), com piloto v3 e sem capturas/GDB;
  - apresenta progresso percentual e ETA conforme as batalhas terminam;
  - toca som e exibe notificação ao terminar;
  - grava resultados em uma pasta nova sob `D:\\Zohar-LocalExport-Reports\\`.
- A CI prepara um ZIP separado `x1-battle-text-sweep-windows.zip`, com o app Windows construído, `zscript.exe`, scripts Python e fontes estáticas mínimas de mapa necessárias para a análise da campanha. O artefato Actions `x1-battle-text-sweep-windows` tem retenção de 30 dias.
- O workflow testa a sintaxe PowerShell 5.1 e o teste Python valida o caminho explícito de `zscript` e a opção de não gravar capturas.
- **Limite:** o ZIP e o runner ainda não foram executados no Windows do usuário. A compilação e os testes da próxima CI precisam aprovar a geração/empacotamento do kit; depois, o gate local é uma única execução de `Run-X1BattleTextSweep.ps1`. Isso não substitui a comparação visual final no jogo.
- Os CSVs contêm mensagens do jogo e permanecem localmente no D:. Não enviar ISO, `main.zpk`, logs integrais ou dados de jogo ao GitHub.

#### Próxima ordem
1. Confirmar a próxima CI: Python do catálogo, teste da opção `--no-captures`/caminho `--zscript`, build/testes Windows e Linux, parser PowerShell e geração do kit ZIP Windows.
2. Depois de o artefato existir, entregar o ZIP e pedir somente a execução do único runner PowerShell no Windows. O script usa o `main.zpk` já instalado e não pede token, anexos, ZIPs de ISO ou recompilação local.
3. A partir de `battle-texts-summary.csv`, verificar batalhas sem relatório, mensagens truncadas e eventos descartados; usar `battle-texts.csv` localmente para conferir o texto realmente exibido.
4. Manter o gate manual ZMOD dos 760 overrides pausado. Não gerar nem instalar ZPK até existir um procedimento simples e aprovado.
5. Depois do catálogo Think, retomar as demais famílias PT-BR de Episode I, classificando o que já chega automaticamente pelo pack convertido antes de criar novos overrides.

#### Integridade do fork após CI #288
- HEAD-base desta atualização: `6b58e36ac77fb3642641198b078d079cf6c1a911`.
- Antes do novo commit, `work/ptbr-compat` estava **625 commits à frente e 0 atrás**; fork `main` continuava em `edad942ec37448c0740d9e282a8aaea24f88583e`. Com esta atualização de código/documentação, a branch passa a 626 commits à frente e 0 atrás.
- Nenhuma escrita em fork `main` ou upstream, nenhum merge/rebase/force-push, nenhuma release/publicação e nenhum dado real do usuário foi enviado ao repositório.

### 31/12/2026 — CI #289: Linux aprovada, correção do runner Windows e processo multiplataforma

- Run #289, ID 52952912342, HEAD `61e0ad44d2c209d4e37ad164f7ae1f8030a327b3`:
  - Linux x86_64: Configure, Build e Test synthetic disc converters = success.
  - Windows x86_64: parou na checagem PowerShell 5.1 antes de Configure/Build; o log apontou string sem terminador na última linha do runner, após o parser ler caracteres acentuados de um arquivo UTF-8 sem BOM usando a página de código legacy do Windows PowerShell.
  - O teste Python do catálogo de mensagens e o teste das opções do sweep passaram antes da etapa PowerShell.
  - Release = skipped. Não contar a execução #289 como aprovação global.
- Corrigido o runner `tools/sweep/Run-X1BattleTextSweep.ps1` para conter somente ASCII e usar `$Python.Path` ao invocar o launcher `py.exe`. Essa alteração afeta somente mensagens de status e a chamada do launcher; não modifica o relatório, os bytes dos textos do jogo ou a codificação HEX/Base64.
- Revisão da função `run_once` revelou outra incompatibilidade real que precisa ser corrigida antes de entregar o kit: o caminho original sempre usava `stdbuf -oL`, `start_new_session=True` e `os.killpg`, todos específicos de POSIX.
- Nova implementação de `battle_process_launch`/`battle_process_stop`:
  - POSIX preserva `stdbuf -oL`, `start_new_session=True` e `killpg`.
  - Windows lança `zohar.exe` diretamente com `CREATE_NEW_PROCESS_GROUP` e usa `Popen.kill()` em timeout ou deteção de upload lento. A leitura antecipada da taxa de upload é desativada no Windows, pois stdout redirecionado pode ficar totalmente bufferizado sem `stdbuf`.
  - O backtrace GDB no timeout só é chamado quando `--no-gdb` não foi passado; o runner local usa `--no-gdb`, portanto não tenta invocar GDB no Windows.
- `test_x1_battle_sweep_options.py` agora simula ambos os caminhos de lançamento e testa a terminação Windows através de um Popen fake; no POSIX confirma que o wrapper de line buffering e o isolamento de sessão continuam.
- A checagem PowerShell da CI agora também rejeita qualquer byte não ASCII no runner, para impedir regressão por encoding legacy.
- Próxima CI #290 deve verificar o parser Windows PowerShell 5.1, testes Python de opções/processo, builds e CTest, e geração do ZIP autônomo.
- Kit ZIP e execução real no PC do usuário continuam pendentes; não afirmar que o runner já foi executado localmente.

#### Próxima ordem corrigida
1. Validar CI #290 inteira, incluindo execução do step de geração/upload do artifact Windows `x1-battle-text-sweep-windows`.
2. Só após artifact gerado, fornecer um ZIP e um único comando PowerShell 5.1 contra `%APPDATA%\\zohar\\data\\x1\\main.zpk`.
3. Depois do relatório local, verificar coverage, mensagens truncadas e batalhas sem relatório; manter CSV e textos do jogo locais até selecionar o necessário.
4. Prosseguir com as próximas famílias PT-BR de Episode I; ZMOD de 760 overrides permanece fora do caminho crítico.

### 31/12/2026 — CI #290: runner ASCII/Windows portability e kit de coleta gerado

- GitHub Actions run #290, ID 52954528465, HEAD avaliado `8a51c3d055c69872a6777970b54e740d224856bc`: conclusão global **success**.
- Windows x86_64:
  - PowerShell 5.1 parse + guarda ASCII: success.
  - Build: success.
  - Test synthetic disc converters: success.
  - Preparação do kit Windows: success.
  - Upload do artefato: success.
- Linux x86_64: job completed, conclusão success.
- O runner PowerShell foi convertido para ASCII e invoca Python via `$Python.Path`, evitando dependência de BOM/codepage no Windows PowerShell 5.1.
- O sweep agora escolhe processo por plataforma: Windows usa `CREATE_NEW_PROCESS_GROUP` + `Popen.kill()`; POSIX mantém `stdbuf -oL`, `start_new_session` e `killpg`. O teste Python exercita os dois caminhos e o runner passa `--no-gdb`, portanto não tenta GDB em timeout.
- O kit inclui o aplicativo Windows staged, `zscript.exe`, scripts de sweep, arquivos de mapa necessários e o PowerShell runner. O artefato Actions tem nome `x1-battle-text-sweep-windows`, ID 18325063196, retenção de 30 dias.
- O pacote local normalizado entregue como `x1-battle-text-sweep-windows.zip` mantém diretórios com separadores ZIP portáveis e exclui ISO, `main.zpk`, saves e dados reais do usuário. O script lê o `main.zpk` existente em `%APPDATA%\\zohar\\data\\x1\\main.zpk`, sem alterá-lo, e grava relatórios em `D:\\Zohar-LocalExport-Reports\\`.
- **Limite:** o ZIP/runner ainda não foi executado no PC local do usuário. O teste PowerShell da CI valida sintaxe e conteúdo, não substitui a execução de runtime no pack dele.

#### Próximo passo local — um único comando
Depois de extrair o ZIP para uma pasta, executar no Windows PowerShell 5.1:
```powershell
Set-ExecutionPolicy -Scope Process Bypass
& 'D:\X1-Battle-Text-Sweep\Run-X1BattleTextSweep.ps1'
```
O nome da pasta de extração pode ser escolhido pelo usuário, ajustando apenas o caminho da segunda linha. O runner usa o pack padrão do perfil Zohar e suporta `-PackPath` caso ele esteja em outro local. Compartilhar depois somente a contagem final e os status de truncamento/perda; manter o CSV com textos do jogo local até selecionar mensagens específicas.

#### Integridade do fork
- HEAD antes desta atualização documental: `8a51c3d055c69872a6777970b54e740d224856bc`.
- Fork `main` permaneceu em `edad942ec37448c0740d9e282a8aaea24f88583e`; branch `work/ptbr-compat` estava 627 commits à frente e 0 atrás.
- Nenhuma escrita em `main`/upstream, nenhum merge/rebase/force-push, release ou publicação.


### 01/01/2027 — captura integral de traceback no runner do catálogo Think

#### Execução local e diagnóstico do wrapper
- O usuário executou o kit Windows gerado pela CI #290. O runner identificou o executável, o main.zpk padrão em modo somente leitura e criou a pasta de saída D:\Zohar-LocalExport-Reports\x1-battle-texts-20270101-190459.
- O console mostrou apenas o início de um traceback Python (Traceback (most recent call last):) e apontou a linha do runner que executava Python com stderr mesclado por 2>&1. O trecho recebido não contém a exceção nem as linhas finais do traceback; a causa interna do Python permanece desconhecida.
- Causa confirmada da perda de diagnóstico: o runner define ErrorActionPreference = Stop e mesclava stderr nativo do Python à pipeline PowerShell. A primeira linha de stderr pode ser tratada como NativeCommandError e interromper a pipeline antes das linhas seguintes. Isso explica a saída incompleta, mas não prova que a causa do processo Python seja o PowerShell.
- Preservar a pasta de saída dessa tentativa como evidência. Não inferir que battle-texts.csv, battle-texts-summary.csv ou os resultados de runtime foram gerados sem verificar os arquivos. Não apagar nem reutilizar essa pasta.

#### Correção implementada nesta branch (aguardando CI)
- O runner redireciona somente stderr do Python para python-stderr.log dentro da nova pasta da execução; stdout continua na pipeline que atualiza progresso percentual e ETA.
- Depois da saída do processo, captura imediatamente LASTEXITCODE, imprime o log Python completo no console e mantém a verificação de código de saída e da existência de battle-texts-summary.csv. A captura não remove nem relaxa qualquer gate.
- A checagem Windows PowerShell 5.1 da CI verifica que a forma antiga 2>&1 não voltou, exige o novo arquivo de log e executa um probe sintético de stderr nativo com ErrorActionPreference = Stop.
- A alteração não modifica x1_battle_sweep.py, a lógica de leitura do pack, os dados do usuário ou o conteúdo de mensagens. Ainda não foi executada localmente; a exceção Python subjacente só poderá ser diagnosticada após uma nova execução com o traceback completo.
- A última CI aprovada do código anterior é a #290, run 52954528465, HEAD 8a51c3d055c69872a6777970b54e740d224856bc. A CI desta correção está pendente e não deve ser declarada aprovada até existir uma execução concluída.

#### Revisão upstream 0.5.1
- A última GitHub Release publicada continua sendo 0.5.0. A tag 0.5.1 existe e aponta para d51117269e85bcfdfbbbd9f73504bc5afd44dcb9, que também é o HEAD atual do upstream main. A comparação 0.5.0...0.5.1 contém 13 commits.
- A correção upstream de neblina X1 (ecabeca170a0df14cd36a56574677a2b11ddb945) já está representada no fork pelo commit 1aa774a032e2fd001d87daf67de61c4e36ccce34; não foi reaplicada.
- O commit upstream 84eab72182b94de670d20fa9aca598a59241b16e adiciona ao ZMOD suporte às variantes de imagens de botão #xbox, #swap e #xbox-swap, inclusive twins de fonte e assets DDS/PNG. É relevante antes da futura etapa de mods de imagens, mas não altera o catálogo atual de mensagens Think; fica registrado como port técnico pendente antes de começar essa etapa visual.
- Os outros commits de 0.5.1 tratam, entre outros pontos, de autoset opcional, sincronização de áudio/vídeo e ajustes de renderização. Nenhum deles muda a rotina atual de leitura de mensagens Think. Não foi feito merge/sync amplo do upstream.

#### Próximos passos
1. Confirmar a CI da correção do runner.
2. Baixar o novo artifact Windows gerado pela CI e executar o runner atualizado uma única vez, preservando a saída em D:.
3. Ler o traceback completo de python-stderr.log para identificar a causa interna; corrigir apenas a causa comprovada, sem alterar o main.zpk e sem enfraquecer verificações de cobertura/truncamento.
4. Após o sweep gerar relatórios, revisar batalhas sem relatório, mensagens truncadas e eventos perdidos antes de usar o catálogo para orientar a próxima família de trabalho do Episode I.

Nenhuma ISO, string de jogo, CSV, pack ou dump foi adicionado ao repositório. Nenhuma alteração em fork main ou upstream, sem merge/rebase/force-push, sem release e sem publicação no catálogo RecompLauncher.

### 01/01/2027 — CI #291 rejeitou o primeiro método de redirecionamento

- A CI #291 (run 53207496702, commit 35158b8a9e5d5583662c5570376edf1c624a599c) confirmou no Windows PowerShell 5.1 que até a tentativa de enviar stderr de cmd.exe para um arquivo por meio de 2> gerou NativeCommandError com ErrorActionPreference = Stop. A verificação sintética falhou no passo de runner; portanto, a correção desse commit não foi aprovada e não deve ser usada.
- Esse resultado corrige a hipótese anterior: a saída de erro de um processo nativo não foi isolada por 2> nesse ambiente. A falha não foi ignorada nem marcada como aprovada; a CI detectou o problema antes de produzir um novo kit.
- A estratégia substituta usa Start-Process com RedirectStandardOutput e RedirectStandardError, redirecionando os handles nativos do processo diretamente para python-stdout.log e python-stderr.log. O runner acompanha stdout por FileStream compartilhado para manter progresso e ETA, lê stderr completo depois da saída e obtém ExitCode diretamente do objeto Process.
- A CI testa a captura dos dois canais e a leitura incremental de stdout enquanto cmd.exe ainda está ativo. A nova estratégia ainda precisa passar no workflow completo; nenhum resultado foi presumido.


### CI #291 — falha confirmada no redirecionamento 2> e reconstrução do runner

- A CI #291 (run 53207496702, commit 35158b8a9e5d5583662c5570376edf1c624a599c) falhou no Windows PowerShell 5.1: o teste sintético de cmd.exe confirmou que a tentativa 2> ainda gerava NativeCommandError com ErrorActionPreference = Stop. A primeira correção foi rejeitada; nenhum artifact novo foi produzido a partir dela.
- A estratégia substituta usa Start-Process com RedirectStandardOutput e RedirectStandardError, redirecionando handles nativos diretamente para python-stdout.log e python-stderr.log. O runner acompanha stdout por FileStream com FileShare.ReadWrite para manter progresso percentual e ETA, lê stderr integral depois da saída e obtém ExitCode diretamente do objeto Process.
- O workflow verifica sintaxe/ASCII, testa a captura dos dois canais e testa a leitura incremental de stdout enquanto cmd.exe ainda está ativo. A CI #292 desta revisão ainda precisa ser concluída antes de disponibilizar o novo kit.

### Revisão da montagem do runner — commit da7f0e0

- A revisão de origem após o commit da7f0e0 encontrou uma duplicação estrutural no arquivo PowerShell produzido durante a montagem da alteração. Essa versão foi identificada antes da conclusão da CI #292 e não foi disponibilizada ao usuário.
- O runner foi reconstruído diretamente da versão limpa do commit 35158b8, por substituição de linhas delimitadas; a nova checagem local de estrutura confirma apenas uma diretiva CmdletBinding, uma função Show-FinishNotice, uma função de quoting e uma chamada Start-Process.
- A nova CI #292 é a primeira validação válida do runner reconstruído. Até a conclusão, o kit permanece bloqueado para distribuição.

### CI #294 — correção da asserção estática do runner

- A CI #294 (run 53208015874, commit 11b57ba87f462367a546b96e60842796a18560ed) passou pelos testes Python anteriores e pela análise sintática/ASCII do runner, mas falhou no passo PowerShell porque o workflow ainda exigia a string do comando antigo com 2> $PythonErrorPath. O runner já havia migrado para Start-Process; a asserção do workflow ficou desatualizada.
- O teste real de Start-Process (stdout/stderr separados e leitura incremental do arquivo enquanto o processo está ativo) não chegou a executar nessa run. Portanto, a captura por handles do processo ainda não está validada por CI.
- A asserção estática foi atualizada para exigir Start-Process, RedirectStandardOutput, RedirectStandardError e FileShare.ReadWrite, além de rejeitar as formas antigas de chamada nativa. A próxima CI é o gate que deve executar o probe completo.

### CI #295 — Start-Process chegou à leitura ao vivo; exit code pendente

- A CI #295 (run 53208156024, commit 449ac9af9dfb2fc4b312b0209d4a18223f546bbb) passou pelos testes Python anteriores e pela análise sintática/ASCII. O passo Windows iniciou Start-Process, criou o arquivo de stdout e abriu o fluxo para leitura enquanto cmd.exe estava ativo; o teste parou ao consultar ExitCode, que veio vazio no objeto retornado naquele ponto.
- Por causa da ordem das asserções, a CI #295 não confirmou ainda a presença da linha esperada no stdout nem a gravação do marcador no stderr. A captura dos dois canais segue não aprovada.
- O runner e o probe agora chamam Refresh() após WaitForExit(), capturam ExitCode em variável e rejeitam explicitamente valor nulo. A próxima CI deve validar essa leitura antes de testar os marcadores de stdout/stderr.
### CI #296 — ExitCode ausente no objeto Start-Process; nova estratégia com sentinel

- A CI #296 (run 53208348215, commit c0b0e3301d97ecac68badd3893811ed16d647cbb) passou os testes Python anteriores e a abertura/leitura compartilhada do arquivo stdout. O probe falhou porque `Start-Process -PassThru` não expôs um `ExitCode` utilizável mesmo depois de `WaitForExit()` e `Refresh()`; não houve confirmação final do marcador stderr nem aprovação do método.
- O runner não deve depender dessa propriedade. A nova estratégia cria um wrapper `.cmd` dentro da pasta local da execução: ele executa py.exe com os argumentos já escapados, grava imediatamente `%ERRORLEVEL%` em `python-exit-code.txt` e retorna o mesmo código. `Start-Process` controla a vida do processo e redireciona os handles nativos para stdout/stderr, sem ler `.ExitCode`.
- O probe Windows PowerShell 5.1 executa um `.cmd` sintético que escreve um marcador em stdout, outro em stderr e produz deliberadamente o código 7 num subprocesso; o teste verifica leitura incremental de stdout e o sentinel `7` sem depender de `Process.ExitCode`.
- Essa revisão ainda aguarda CI. Não liberar nem usar o kit até o teste PowerShell passar e o job Windows completar o build/artefato.
### CI #297 — sentinel de saída validado; redirecionamento do stderr ainda falhou

- A CI #297 (run 53208777051, commit fc87c4eec20fc50fadf3c35129e38426e3faca40) passou a leitura incremental de stdout e confirmou que o wrapper `.cmd` preservou o código não zero `7` no arquivo sentinel. O passo ainda falhou porque o marcador stderr não estava presente no arquivo esperado; portanto, não se pode afirmar que a captura de stderr passou.
- A estratégia foi ajustada para que o próprio CMD redirecione a chamada de py.exe (`1>` e `2>`) diretamente aos arquivos python-stdout.log e python-stderr.log. Start-Process acompanha somente a vida do shell wrapper, sem fazer o redirecionamento dos fluxos do Python.
- O novo probe cria um batch que executa um CMD filho produtor dos dois canais e redireciona os handles no nível do shell, enquanto o processo externo continua acompanhado com FileShare.ReadWrite. Em caso de falha, a mensagem inclui o conteúdo observado dos dois arquivos para diagnóstico.
- O teste ainda precisa passar no Windows PowerShell 5.1 e o workflow completo precisa terminar com sucesso antes de gerar novo kit Windows.
### CI #298 — alinhar marcadores estáticos ao redirecionamento feito pelo CMD

- A revisão `2b777733` moveu a captura dos canais Python para os operadores `1>` e `2>` dentro do arquivo `.cmd`; por isso, `RedirectStandardOutput` e `RedirectStandardError` deixaram de ser componentes do runner Python e não devem ser exigidos pela lista de marcadores.
- A etapa PowerShell da CI foi atualizada para exigir os nomes reais dos logs, o sentinel e o wrapper batch, enquanto verifica explicitamente os redirecionamentos dentro do batch e rejeita o uso antigo de `Start-Process` para os arquivos de fluxo Python.
- A CI associada ao commit `2b777733` ainda não é considerada aprovada; o job precisa executar o probe e terminar o build Windows.
### CI #299 — probe com CMD filho não produziu o marcador stdout

- A CI #299 (run 53209211281, commit d256db11562eb2c62e9be8d5defde777771e4013) falhou no passo PowerShell porque o probe com um CMD filho não deixou o marcador `stdout-probe` visível no arquivo acompanhado. O teste parou antes de validar o sentinel e o stderr nessa execução. A job Windows falhou; estado observado das jobs: windows-x86_64=completed/failure, linux-x86_64=in_progress/null.
- Para remover a ambiguidade de quoting entre dois shells CMD, o probe foi simplificado para executar diretamente o `python.exe` disponibilizado pelo setup-python da CI. O próprio Python escreve, com flush explícito, em stdout e stderr, espera dois segundos e sai com código 7; o batch redireciona cada canal para o arquivo correspondente e grava o ERRORLEVEL no sentinel.
- Isso valida o mesmo formato de processo nativo que o runner precisa capturar, com marcador stdout disponível durante a execução. A CI seguinte é a primeira execução deste probe simplificado; nenhum artifact foi liberado.

### 01/01/2027 — CI #300: validação do runner concluída; build ainda em execução

#### Alteração do runner e prova Windows PowerShell 5.1
- Commit testado: `7a26c45056d0576b4d32cd9b2d1d647bf057dbe9` (run #300, ID `53209414049`).
- O runner não redireciona `stderr` nativo para uma pipeline PowerShell. Ele cria um `.cmd` dentro da pasta exclusiva da execução; o `.cmd` chama `py.exe -3` com argumentos escapados, redireciona a saída do Python diretamente para `python-stdout.log` e `python-stderr.log`, grava `%ERRORLEVEL%` em `python-exit-code.txt` e retorna o mesmo código.
- O PowerShell acompanha o arquivo stdout com `FileShare.ReadWrite`, preservando o progresso percentual e a ETA. O arquivo de erro é impresso integralmente depois que o processo termina; o sentinel é validado como inteiro e o gate de saída não zero permanece ativo.
- A etapa `Check the PowerShell 5.1 X1 battle sweep runner` da job Windows da CI #300 concluiu com `success`. O probe executou o `python.exe` da CI, escreveu marcadores com flush explícito em stdout e stderr, permaneceu ativo por dois segundos e terminou deliberadamente com código 7. O teste confirmou a leitura incremental de stdout enquanto o processo estava ativo, o marcador stderr no arquivo correto e o código 7 no sentinel.
- Todos os testes prévios à compilação na job Windows também concluíram sem falha: testes Python de recursos, catálogo de mensagens de batalha, portabilidade do sweep e demais verificações PowerShell 5.1 (incluindo auditorias visuais/OV02).

#### Estado da execução Actions no momento deste registro
- Run #300: `https://github.com/mYagoSec/project-zohar-ptbr/actions/runs/53209414049`, HEAD `7a26c45056d0576b4d32cd9b2d1d647bf057dbe9`.
- Estado observado: linux-x86_64: job=in_progress/sem conclusão, Configure=success, Build=in_progress, testes=pending, archive=pending, kit=pending, falhas=[]; windows-x86_64: job=in_progress/sem conclusão, Configure=success, Build=in_progress, testes=pending, archive=pending, kit=pending, falhas=[].
- Linux e Windows já concluíram `Configure` com sucesso e estavam executando `Build` quando esta nota foi escrita. Nenhuma falha de build havia sido reportada; os testes CTest, o archive de CI e a preparação/upload do kit X1 ainda não tinham iniciado. Não declarar a CI completa nem o artefato como aprovado até o estado final do run.
- A última CI inteiramente aprovada ainda é a #290 (run `52954528465`), que gerou o artifact Windows anterior `18325063196`; esse kit é anterior à correção de captura e não deve ser reutilizado para esta tentativa.

#### Próximo passo e limites
1. Acompanhar a CI #300 até ambos os builds, os testes sintéticos e o upload do kit Windows concluírem; registrar os resultados reais e o ID/expiração do artifact.
2. Se a CI #300 terminar com sucesso e produzir o kit, baixar somente o artifact `x1-battle-text-sweep-windows` dessa execução, extrair em uma pasta nova em D: e executar uma única vez. Não sobrescrever nem apagar a pasta da tentativa anterior.
3. Conferir `python-stderr.log` e `python-exit-code.txt`; a exceção interna Python da tentativa de 01/01 ainda é desconhecida. O probe CI valida o mecanismo de captura, não prova que o sweep real termina com sucesso.
4. Depois da execução local, analisar os relatórios de cobertura, batalhas não executadas, resultados incompletos/truncados e eventos perdidos antes de mudar para a próxima família de texto/dados do Episode I.

Nenhum dado protegido do jogo, ISO, pack, texto traduzido, CSV ou dump foi enviado ao repositório. `main.zpk` continua somente leitura. Não houve merge/rebase/force-push, alteração de `main`, mudança no upstream, release publicada ou submissão ao catálogo público RecompLauncher.