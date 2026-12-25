# Programas, sem administrador
Veja antes o que já existe no computador. Baixe **só do site oficial**, confira a soma SHA-256 quando publicada e use a versão portátil.

| Programa | Para quê | Como, sem administrador |
|---|---|---|
| Python 3.11 ou mais novo | Tudo. A simulação usa só o que já vem nele | python.org, "instalar só para mim" |
| Blender 4.5 ou mais novo | Imagens, 360, luz do passeio | blender.org, arquivo `.zip` portátil, abrir em pasta do usuário |
| FreeCAD | Modelo para o arquiteto: FCStd e IFC (`cad.py`) | freecad.org, versão portátil. No Windows, `freecadcmd.exe` fica em `bin` |
| ezdxf, matplotlib, Pillow | Planta em DXF, PDF e PNG | `python -m venv planta-venv` e `pip install ezdxf matplotlib pillow` |
| shapely, numpy | Só para a manobra de carros no estacionamento | `pip install shapely numpy` |
| Playwright + Chrome | Testar as páginas | `pip install playwright`; os testes usam o Chrome instalado |
| Node, three, esbuild | Só para **mudar** `andar.js`; o arquivo pronto já vem na skill | Node `.zip`; `npm i three@0.188 esbuild` numa pasta à parte |
| LibreCAD ou QCAD | Opcional: abrir o DXF sem AutoCAD | librecad.org, qcad.org |

- **Qual Python roda o quê:** `planta.py` usa o ambiente com ezdxf; os `teste_*.py` de página usam o que tem Playwright; `cena.py` roda dentro do Blender e `cad.py` dentro do `freecadcmd`; o resto roda em qualquer Python.
- Versões portáteis costumam estar em `%LOCALAPPDATA%\Programs`. Procure antes de baixar.
- Guarde o ambiente Python e os programas **fora** de pasta sincronizada (OneDrive, Drive): milhares de arquivos pequenos travam a sincronização.
- Terminal do Windows quebra acento: `python -X utf8`.
- Placa de vídeo: o Cycles usa OPTIX ou CUDA (NVIDIA), HIP (AMD) ou o processador. `cena.py` escolhe sozinho.
- Tempo de referência numa placa de entrada de 4 GB: imagem de estudo em segundos, final em um a poucos minutos, 360 com 20 pontos em dezenas de minutos.
- Se houver outro computador com placa melhor, rode lá o mesmo programa e compare uma imagem antes de confiar.
- O arquivo aberto pela família deve funcionar **sem internet e com dois cliques**.
