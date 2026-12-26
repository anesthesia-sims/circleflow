// SPDX-License-Identifier: MIT
// CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
/* 図の取り出し。17 枚の図は大部分が同じ部品なので、ページには重なりを除いた行の表（#figLines）と、
 * 図ごとの行の並び（#figRuns：名前 → [id に付ける印, 始めの行, 行数, 始めの行, 行数, …]）だけを置き、
 * 表示するときに元の SVG に戻す。表は build_page.py の pack_figures() が作る */
window.figureSource = (linesText, runs) => {
  const lines = linesText.split('\n');
  return name => {
    const [mark, ...at] = runs[name], out = [];
    for (let i = 0; i < at.length; i += 2) out.push(...lines.slice(at[i], at[i] + at[i + 1]));
    // 同じページに何枚も置くので、id と、id を指すところに図ごとの印を付ける
    return out.join('\n').replace(/\bid="([^"]+)"/g, `id="$1-${mark}"`).replace(/url\(#([^)]+)\)/g, `url(#$1-${mark})`)
      .replace(/href="#([^"]+)"/g, `href="#$1-${mark}"`);
  };
};
