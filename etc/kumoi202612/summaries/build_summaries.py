"""日本語要約の個別PDFと合冊版をXeLaTeXで生成する。"""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'sources'
PAPERS = [
    ('01', '01_Teunter_2010_複合二項需要_日本語要約'),
    ('05', '05_Prak_2017_安全在庫の不足_日本語要約'),
    ('06', '06_Prak_2019_推定不確かさと予測分布_日本語要約'),
    ('02', '02_Syntetos_2012_需要分布と在庫成績_日本語要約'),
    ('04', '04_Babai_2022_リードタイム分散_日本語要約'),
    ('13', '13_Teunter_2010_ABC区分と費用_日本語要約'),
]

def build():
    with tempfile.TemporaryDirectory(prefix='kumoi_summary_build_') as tmp:
        temp = Path(tmp)
        outputs = []
        for number, name in PAPERS + [('all', '推奨6論文_日本語要約集')]:
            if number == 'all':
                body = '\\input{guide.tex}\n\\newpage\n' + '\n\\newpage\n'.join(
                    f'\\input{{{n}.tex}}' for n, _ in PAPERS)
            else:
                body = f'\\input{{{number}.tex}}'
            tex = temp / f'{number}_summary.tex'
            tex.write_text('\\input{preamble.tex}\n\\begin{document}\n' + body + '\n\\end{document}\n')
            for _ in range(2):
                run = subprocess.run(
                    ['xelatex', '-interaction=nonstopmode', '-halt-on-error',
                     f'-output-directory={temp}', str(tex)],
                    cwd=SRC, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                if run.returncode:
                    raise RuntimeError(run.stdout[-7000:])
            log = tex.with_suffix('.log').read_text(errors='replace')
            warnings = [x for x in log.splitlines() if any(y in x for y in
                        ['Overfull', 'Missing character', 'LaTeX Warning:'])]
            dest = ROOT / f'{name}.pdf'
            shutil.copy2(tex.with_suffix('.pdf'), dest)
            outputs.append(dest)
            print(f'{dest.name}: {warnings if warnings else "組版警告なし"}', flush=True)
        return outputs

if __name__ == '__main__':
    build()
