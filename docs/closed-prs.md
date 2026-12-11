# Closed pull requests

Every pull request opened by `Shengcun-Scanner` that is now closed, with the reason it
closed. Written by hand from the GitHub threads, most recently on 11 December 2026; the
numbers are checked against GitHub search each time the page is touched.

A close is not one thing. A maintainer can decline the change, take it another way, or say
nothing at all; a bot can sweep a stale branch; a project can require private disclosure; and
some closes are our own fault, when the patch we pushed was malformed or duplicated a newer
pull request of ours. Each row below carries the sentence that decided it, so the count can
be checked against the thread instead of trusted.

**54 closed** (23 merged, 31 closed without a merge)

| category | count | what it means |
|---|---|---|
| `merged` | 23 | a maintainer merged our change into the project |
| `no-response` | 7 | closed with no maintainer reply at all — abandoned, stale, or swept up in a bulk cleanup |
| `superseded` | 6 | the tree already had the fix, or another contributor's pull request carried it |
| `our-duplicate` | 4 | we closed it ourselves: a newer pull request of ours carried the same change |
| `our-tooling` | 4 | we closed it ourselves: the patch we pushed was malformed or incomplete, so the mistake was ours |
| `accepted-upstream` | 3 | a maintainer took the change, but not through our branch — rewritten, or applied in another pull request |
| `declined` | 2 | a maintainer said the change is not wanted, or the workflow it touched is being removed |
| `other` | 2 | a human closed it for a reason that fits none of the above; the deciding sentence is quoted in the row |
| `legacy-code` | 1 | the maintainer said the code is remnants of an earlier change and is being removed |
| `policy` | 2 | the project requires private disclosure instead of a public pull request, or does not accept agent-authored contributions |
| `legacy-code` | 1 | the repository is archived, or the maintainer is retiring the code the patch touched |

## Closed without a merge

| repo | PR | category | evidence |
|---|---|---|---|
| ACCESS-NRI/access-esm1.6-configs | [#1136](https://github.com/ACCESS-NRI/access-esm1.6-configs/pull/1136) | `accepted-upstream` | maintainer said: 'changes are definitely needed' |
| DougTrajano/pydantic-ai-skills | [#110](https://github.com/DougTrajano/pydantic-ai-skills/pull/110) | `accepted-upstream` | maintainer said: 'Thanks for the report and the fix' |
| dengmeiluan/ticket-monitoring | [#17](https://github.com/dengmeiluan/ticket-monitoring/pull/17) | `accepted-upstream` | maintainer said: 'now in `main' |
| NASAWaterInsight/NLDAS-3 | [#44](https://github.com/NASAWaterInsight/NLDAS-3/pull/44) | `declined` | maintainer said: 'no longer a necessary' |
| braydenanderson2014/C-Arduino-Libraries | [#329](https://github.com/braydenanderson2014/C-Arduino-Libraries/pull/329) | `declined` | maintainer said: 'irrelevant' |
| microsoft/Agents-for-net | [#1095](https://github.com/microsoft/Agents-for-net/pull/1095) | `legacy-code` | maintainer said: 'remnants of an earlier' |
| 2026-F/Artbid | [#169](https://github.com/2026-F/Artbid/pull/169) | `no-response` | no comment at all |
| Co-Fism/O-API | [#28](https://github.com/Co-Fism/O-API/pull/28) | `no-response` | no comment at all |
| NWACus/web | [#1516](https://github.com/NWACus/web/pull/1516) | `no-response` | no comment at all |
| PSITS-UCMAIN/psits-web-react | [#722](https://github.com/PSITS-UCMAIN/psits-web-react/pull/722) | `no-response` | no comment at all |
| cds-snc/ai-answers | [#2088](https://github.com/cds-snc/ai-answers/pull/2088) | `no-response` | no comment at all |
| makura-games/lust-station | [#707](https://github.com/makura-games/lust-station/pull/707) | `no-response` | no comment at all |
| mapping-commons/rda-fair-mappings | [#144](https://github.com/mapping-commons/rda-fair-mappings/pull/144) | `no-response` | no comment at all |
| makura-games/fish-station | [#690](https://github.com/makura-games/fish-station/pull/690) | `other` | we replied, no maintainer verdict |
| upx/upx | [#18977](https://github.com/upx/upx/pull/18977) | `other` | last word from jreiser |
| microsoft/Agents-for-net | [#1096](https://github.com/microsoft/Agents-for-net/pull/1096) | `our-duplicate` | our closing note: 'duplicate of #1095' |
| oscript-library/gitsync | [#399](https://github.com/oscript-library/gitsync/pull/399) | `our-duplicate` | our closing note: 'Duplicate of #397' |
| sportorg/pysport | [#582](https://github.com/sportorg/pysport/pull/582) | `our-duplicate` | our closing note: 'Superseded by #583' |
| tuiparts/tuiparts | [#110](https://github.com/tuiparts/tuiparts/pull/110) | `our-duplicate` | our closing note: 'Duplicate of #107' |
| bcgov/bcparis-service | [#384](https://github.com/bcgov/bcparis-service/pull/384) | `our-tooling` | our closing note: 'malformed' |
| oscript-library/gitsync | [#398](https://github.com/oscript-library/gitsync/pull/398) | `our-tooling` | our closing note: 'malformed' |
| r-shafi/open-movie-tracker | [#25](https://github.com/r-shafi/open-movie-tracker/pull/25) | `our-tooling` | our closing note: 'malformed' |
| tuiparts/tuiparts | [#109](https://github.com/tuiparts/tuiparts/pull/109) | `our-tooling` | our closing note: 'malformed' |
| PrestaShop/PrestaShop | [#43532](https://github.com/PrestaShop/PrestaShop/pull/43532) | `policy` | our closing note: 'security process' |
| enesbakis/OpenCS2 | [#21](https://github.com/enesbakis/OpenCS2/pull/21) | `policy` | our closing note: 'SECURITY.md' |
| clearml/clearml-web | [#195](https://github.com/clearml/clearml-web/pull/195) | `superseded` | our closing note: 'already carries' |
| gitdmnt/udamanami | [#78](https://github.com/gitdmnt/udamanami/pull/78) | `superseded` | maintainer said: 'Fixed in #' |
| po-ui/po-angular | [#3008](https://github.com/po-ui/po-angular/pull/3008) | `superseded` | our closing note: 'master already' |
| syssi/esphome-zb-gw03 | [#87](https://github.com/syssi/esphome-zb-gw03/pull/87) | `superseded` | maintainer said: 'Superseded by' |
| syssi/esphome-zb-gw03 | [#86](https://github.com/syssi/esphome-zb-gw03/pull/86) | `superseded` | maintainer said: 'Superseded by' |

## Merged

| repo | PR | category | evidence |
|---|---|---|---|
| AmrMohamed001/Baianat-task | [#32](https://github.com/AmrMohamed001/Baianat-task/pull/32) | `merged` | merged_at is set |
| andrechristikan/ack-nestjs-boilerplate | [#701](https://github.com/andrechristikan/ack-nestjs-boilerplate/pull/701) | `merged` | merged_at is set |
| CloudWaddie/LMArenaBridge | [#187](https://github.com/CloudWaddie/LMArenaBridge/pull/187) | `merged` | merged_at is set |
| Crequency/KitX | [#297](https://github.com/Crequency/KitX/pull/297) | `merged` | merged_at is set |
| FinAegis/core-banking-prototype-laravel | [#1401](https://github.com/FinAegis/core-banking-prototype-laravel/pull/1401) | `merged` | merged_at is set |
| Heistergand/fanfields2 | [#148](https://github.com/Heistergand/fanfields2/pull/148) | `merged` | merged_at is set |
| JohnFawkes/Media-Servarr-Sync | [#196](https://github.com/JohnFawkes/Media-Servarr-Sync/pull/196) | `merged` | merged_at is set |
| JuliaAI/MLJBase.jl | [#1105](https://github.com/JuliaAI/MLJBase.jl/pull/1105) | `merged` | merged_at is set |
| calibrain/shelfmark | [#1718](https://github.com/calibrain/shelfmark/pull/1718) | `merged` | merged_at is set |
| com-lihaoyi/mill | [#7956](https://github.com/com-lihaoyi/mill/pull/7956) | `merged` | merged_at is set |
| cyruzzo/AboveVTT | [#4997](https://github.com/cyruzzo/AboveVTT/pull/4997) | `merged` | merged_at is set |
| jpolvora/agentic-code-reviewers | [#29](https://github.com/jpolvora/agentic-code-reviewers/pull/29) | `merged` | merged_at is set |
| koobiq/design-tokens | [#202](https://github.com/koobiq/design-tokens/pull/202) | `merged` | merged_at is set |
| nixel2007/entity | [#168](https://github.com/nixel2007/entity/pull/168) | `merged` | merged_at is set |
| nrslib/takt | [#2059](https://github.com/nrslib/takt/pull/2059) | `merged` | merged_at is set |
| sameerasw/airsync-mac | [#308](https://github.com/sameerasw/airsync-mac/pull/308) | `merged` | merged_at is set |
| sameerasw/my-internet | [#3513](https://github.com/sameerasw/my-internet/pull/3513) | `merged` | merged_at is set |
| signdict/website | [#1785](https://github.com/signdict/website/pull/1785) | `merged` | merged_at is set |
| NinePiece2/NineLanCacheUI | [#227](https://github.com/NinePiece2/NineLanCacheUI/pull/227) | `merged` | merged 2026-12-11: branch name taken from the environment, not shell text in a write-enabled prettier workflow |
| r-shafi/open-movie-tracker | [#26](https://github.com/r-shafi/open-movie-tracker/pull/26) | `merged` | merged 2026-12-10: pull request title handed to commitlint through env |
| oscript-library/gitsync | [#397](https://github.com/oscript-library/gitsync/pull/397) | `merged` | merged 2026-12-10: pull-request values passed to sonar-scanner through env across three workflows |
| rustdesk/rustdesk | [#17527](https://github.com/rustdesk/rustdesk/pull/17527) | `merged` | merged 2026-12-10: message buffer logged as an argument to printf, not as the format string |
| softwarekleberson/E-commerce | [#26](https://github.com/softwarekleberson/E-commerce/pull/26) | `merged` | merged 2026-12-09: datastores bound to loopback instead of every host interface |
| ayberkaarda/Keystone-ERP | [#97](https://github.com/ayberkaarda/Keystone-ERP/pull/97) | `superseded` | maintainer said: 'the same exposure applied to every service in the compose file and to the dev servers', so it was fixed more broadly |
