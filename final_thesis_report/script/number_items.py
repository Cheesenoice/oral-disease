"""Order figures and tables as they appear in the submitted thesis."""
import re


def finalize(folder, sections, figures, add_figure):
    captions, table_list, ordered = [], [], []
    inline = 0
    for path, body in sections:
        body = body.replace("10.2_caries_full_image_audit.ipynb", "10_2_caries_full_image_audit.ipynb")
        body = body.replace("OCCLSAL_BASELINE_RESULTS.md", "OCCLUSAL_BASELINE_RESULTS.md")
        body = re.sub(r" \(verify exact file spelling using .*?\)", "", body)
        body = body.replace("16_26` onward only if inspecting its separate branch", "16_3_occlusal_source_baseline.ipynb`")
        body = body.replace("OCCLSAL YOLO11n: **70.01%", "OCCLSAL YOLO11n two-class mean: **70.01%")
        body = body.replace("OCCLSAL source-specific result |", "OCCLSAL two-class mean (crowding alone: 57.0% / 24.5%) |")
        out, heading, table, fenced = [], "", False, False
        lines = iter(body.splitlines())
        for line in lines:
            if line.startswith("```mermaid"):
                for other in lines:
                    if other.startswith("```"):
                        break
                inline += 1
                name = f"inline_{inline:02}.png"
                caption = {7: "Interpreting validation results across cohorts.", 8: "Promotion criteria for subsequent training runs."}.get(inline, heading)
                diagram = add_figure(folder / "diagram_assets" / name, caption)
                out.extend(diagram.rstrip().splitlines())
                continue
            if line.startswith("```"):
                fenced = not fenced
            if not fenced:
                if line.startswith("#"):
                    heading = re.sub(r"^[#\s\d.]+", "", line).strip()
                if re.match(r"\*\*Table [\d.]+",line):
                    continue
                if line.startswith("|") and not table:
                    title = f"Table {len(table_list)+1}. {heading.rstrip('.?')}."
                    table_list.append(title)
                    out.append(f"**{title}**")
                table = line.startswith("|")
            out.append(line)
        def renumber(m):
            cap = re.sub(r"^Figure\s+\d+\s*[-:.]\s*", "", m[1], flags=re.I)
            title = f"Figure {len(captions)+1}. {cap}"
            captions.append(title)
            _, src, sha = figures[int(m[3])-1]
            ordered.append((title,src,sha))
            return f"![{cap}]({m[2]})\n**{title}**"
        body = re.sub(r"!\[(.*?)\]\((figure/[^)]+)\)\n\*\*Figure (\d+)\. [^\n]*?\*\*", renumber, "\n".join(out))
        (folder / path).write_text(body+"\n", encoding="utf-8")
        yield body, captions, table_list, ordered

