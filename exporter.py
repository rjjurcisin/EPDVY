import csv
import os
from typing import List, Dict, Any
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def export_to_csv(data: List[Dict[str, Any]], filepath: str) -> str:
    """Exports dataset to a CSV file with utf-8-sig encoding for Excel compatibility."""
    fieldnames = [
        "Canal",
        "Título del Vídeo",
        "URL del Vídeo",
        "Fecha Publicación",
        "Descripción del Vídeo",
        "Comentario Fijado",
        "Origen",
        "Categoría",
        "Tipo",
        "Contenido Encontrado / Prompt",
        "Fragmento / Contexto",
        "videoId",
        "plist",
        "views",
        "thumbnail",
        "Ficha",
        "transcripcion",
        "ultimaActualizacion",
        "estado"
    ]

    with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for item in data:
            transcripcion_texto = item.get("transcripcion", "")
            if len(transcripcion_texto) > 32000:
                txt_path = os.path.join(os.path.dirname(filepath), f"{item.get('videoId', 'transcripcion')}.txt")
                with open(txt_path, "w", encoding="utf-8") as tf:
                    tf.write(transcripcion_texto)
                transcripcion_texto = transcripcion_texto[:32000] + "\n... [Texto truncado, ver archivo adjunto .txt]"

            writer.writerow({
                "Canal": item.get("channel_name", ""),
                "Título del Vídeo": item.get("video_title", ""),
                "URL del Vídeo": item.get("video_url", ""),
                "Fecha Publicación": item.get("upload_date", ""),
                "Descripción del Vídeo": item.get("description", ""),
                "Comentario Fijado": item.get("pinned_comment", ""),
                "Origen": item.get("source", ""),
                "Categoría": item.get("category", ""),
                "Tipo": item.get("type", ""),
                "Contenido Encontrado / Prompt": item.get("content", ""),
                "Fragmento / Contexto": item.get("snippet", ""),
                "videoId": item.get("videoId", ""),
                "plist": item.get("plist", ""),
                "views": item.get("views", 0),
                "thumbnail": item.get("thumbnail", ""),
                "Ficha": item.get("Ficha", ""),
                "transcripcion": transcripcion_texto,
                "ultimaActualizacion": item.get("ultimaActualizacion", ""),
                "estado": item.get("estado", "")
            })

    return filepath

def export_videos_to_csv(videos: List[Dict[str, Any]], filepath: str) -> str:
    """Exports videos metadata dataset to a CSV file with utf-8-sig encoding for Excel compatibility."""
    fieldnames = [
        "Canal",
        "Título del Vídeo",
        "URL del Vídeo",
        "Fecha Publicación",
        "Visualizaciones",
        "Miniatura",
        "Descripción del Vídeo",
        "Transcripción",
        "Última Actualización",
        "Estado",
        "videoId",
        "plist"
    ]

    with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for item in videos:
            transcripcion_texto = item.get("transcripcion", "")
            if len(transcripcion_texto) > 32000:
                txt_path = os.path.join(os.path.dirname(filepath), f"video_{item.get('videoId', 'transcripcion')}.txt")
                with open(txt_path, "w", encoding="utf-8") as tf:
                    tf.write(transcripcion_texto)
                transcripcion_texto = transcripcion_texto[:32000] + "\n... [Texto truncado, ver archivo adjunto .txt]"

            writer.writerow({
                "Canal": item.get("Canal", ""),
                "Título del Vídeo": item.get("Titulo", ""),
                "URL del Vídeo": item.get("URL", ""),
                "Fecha Publicación": item.get("publishedAt", ""),
                "Visualizaciones": item.get("views", 0),
                "Miniatura": item.get("thumbnail", ""),
                "Descripción del Vídeo": item.get("descripcion", ""),
                "Transcripción": transcripcion_texto,
                "Última Actualización": item.get("ultimaActualizacion", ""),
                "Estado": item.get("estado", ""),
                "videoId": item.get("videoId", ""),
                "plist": item.get("plist", "")
            })

    return filepath

def export_to_xlsx(data: List[Dict[str, Any]], filepath: str, videos: List[Dict[str, Any]] = None) -> str:
    """Exports dataset to a beautifully styled Excel (.xlsx) workbook."""
    wb = openpyxl.Workbook()
    ws = wb.active
    # pyrefly: ignore [missing-attribute]
    ws.title = "Recursos y Prompts Encontrados"

    # Ensure grid lines are visible
    # pyrefly: ignore [missing-attribute]
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Canal",
        "Título del Vídeo",
        "URL del Vídeo",
        "Fecha Publicación",
        "Descripción del Vídeo",
        "Comentario Fijado",
        "Origen",
        "Categoría",
        "Tipo",
        "Contenido Encontrado / Prompt",
        "Fragmento / Contexto",
        "videoId",
        "plist",
        "views",
        "thumbnail",
        "Ficha",
        "transcripcion",
        "ultimaActualizacion",
        "estado"
    ]

    # Write Headers with Styles
    header_fill = PatternFill(start_color="1E1E2E", end_color="1E1E2E", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    thin_border = Border(
        left=Side(style="thin", color="DDDDDD"),
        right=Side(style="thin", color="DDDDDD"),
        top=Side(style="thin", color="DDDDDD"),
        bottom=Side(style="thin", color="DDDDDD")
    )

    # pyrefly: ignore [missing-attribute]
    ws.append(headers)

    for col_num in range(1, len(headers) + 1):
        # pyrefly: ignore [missing-attribute]
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border

    # pyrefly: ignore [missing-attribute]
    ws.row_dimensions[1].height = 28

    # Fonts & Alignment for Data Rows
    data_font = Font(name="Segoe UI", size=10)
    link_font = Font(name="Segoe UI", size=10, color="0066CC", underline="single")
    alt_fill = PatternFill(start_color="F8F9FA", end_color="F8F9FA", fill_type="solid")

    for row_idx, item in enumerate(data, start=2):
        transcripcion_texto = item.get("transcripcion", "")
        if len(transcripcion_texto) > 32000:
            txt_path = os.path.join(os.path.dirname(filepath), f"{item.get('videoId', 'transcripcion')}.txt")
            with open(txt_path, "w", encoding="utf-8") as tf:
                tf.write(transcripcion_texto)
            transcripcion_texto = transcripcion_texto[:32000] + "\n... [Texto truncado, ver archivo adjunto .txt]"

        row_values = [
            item.get("channel_name", ""),
            item.get("video_title", ""),
            item.get("video_url", ""),
            item.get("upload_date", ""),
            item.get("description", ""),
            item.get("pinned_comment", ""),
            item.get("source", ""),
            item.get("category", ""),
            item.get("type", ""),
            item.get("content", ""),
            item.get("snippet", ""),
            item.get("videoId", ""),
            item.get("plist", ""),
            item.get("views", 0),
            item.get("thumbnail", ""),
            item.get("Ficha", ""),
            transcripcion_texto,
            item.get("ultimaActualizacion", ""),
            item.get("estado", "")
        ]

        # pyrefly: ignore [missing-attribute]
        ws.append(row_values)
        # pyrefly: ignore [missing-attribute]
        ws.row_dimensions[row_idx].height = 24
        is_even = (row_idx % 2 == 0)

        for col_idx in range(1, len(headers) + 1):
            # pyrefly: ignore [missing-attribute]
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = data_font
            cell.border = thin_border
            if is_even:
                cell.fill = alt_fill

            # Format Video URL and Content URL as clickable hyperlinks
            val = str(cell.value or "")
            if col_idx == 3 and val.startswith("http"):
                cell.hyperlink = val
                cell.font = link_font
            elif col_idx == 10 and val.startswith("http"):
                cell.hyperlink = val
                cell.font = link_font

            # Wrap text for description and pinned comment columns
            if col_idx in [5, 6]:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            # Alignments for short centered fields
            elif col_idx in [4, 7, 8, 9, 13, 15, 17, 18]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    # Auto-adjust Column Widths
    # pyrefly: ignore [missing-attribute]
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val = str(cell.value or "")
            # Truncate large prompt preview for column sizing
            if len(val) > 60:
                length = 60
            else:
                length = len(val)
            if length > max_len:
                max_len = length
        # pyrefly: ignore [missing-attribute]
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # 2. Pestaña de Vídeos Analizados (si se proporciona)
    if videos:
        # pyrefly: ignore [missing-attribute]
        ws_v = wb.create_sheet(title="Vídeos Analizados")
        # Ensure grid lines are visible
        # pyrefly: ignore [missing-attribute]
        ws_v.views.sheetView[0].showGridLines = True

        v_headers = [
            "Canal",
            "Título del Vídeo",
            "URL del Vídeo",
            "Fecha Publicación",
            "Visualizaciones",
            "Miniatura",
            "Descripción del Vídeo",
            "Transcripción",
            "Última Actualización",
            "Estado",
            "videoId",
            "plist"
        ]

        # pyrefly: ignore [missing-attribute]
        ws_v.append(v_headers)

        # Style header
        for col_num in range(1, len(v_headers) + 1):
            # pyrefly: ignore [missing-attribute]
            cell = ws_v.cell(row=1, column=col_num)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border

        # pyrefly: ignore [missing-attribute]
        ws_v.row_dimensions[1].height = 28

        for row_idx, item in enumerate(videos, start=2):
            v_transcripcion = item.get("transcripcion", "")
            if len(v_transcripcion) > 32000:
                txt_path = os.path.join(os.path.dirname(filepath), f"video_{item.get('videoId', 'transcripcion')}.txt")
                with open(txt_path, "w", encoding="utf-8") as tf:
                    tf.write(v_transcripcion)
                v_transcripcion = v_transcripcion[:32000] + "\n... [Texto truncado, ver archivo adjunto .txt]"

            row_values = [
                item.get("Canal", ""),
                item.get("Titulo", ""),
                item.get("URL", ""),
                item.get("publishedAt", ""),
                item.get("views", 0),
                item.get("thumbnail", ""),
                item.get("descripcion", ""),
                v_transcripcion,
                item.get("ultimaActualizacion", ""),
                item.get("estado", ""),
                item.get("videoId", ""),
                item.get("plist", "")
            ]

            # pyrefly: ignore [missing-attribute]
            ws_v.append(row_values)
            # pyrefly: ignore [missing-attribute]
            ws_v.row_dimensions[row_idx].height = 24
            is_even = (row_idx % 2 == 0)

            for col_idx in range(1, len(v_headers) + 1):
                # pyrefly: ignore [missing-attribute]
                cell = ws_v.cell(row=row_idx, column=col_idx)
                cell.font = data_font
                cell.border = thin_border
                if is_even:
                    cell.fill = alt_fill

                # Format Video URL as clickable hyperlink
                val = str(cell.value or "")
                if col_idx == 3 and val.startswith("http"):
                    cell.hyperlink = val
                    cell.font = link_font

                # Wrap text for description and transcription columns
                if col_idx in [7, 8]:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                # Alignments for short centered fields
                elif col_idx in [4, 5, 9, 10, 11, 12]:
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")

        # Auto-adjust Column Widths for Video sheet
        # pyrefly: ignore [missing-attribute]
        for col in ws_v.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val = str(cell.value or "")
                if len(val) > 60:
                    length = 60
                else:
                    length = len(val)
                if length > max_len:
                    max_len = length
            # pyrefly: ignore [missing-attribute]
            ws_v.column_dimensions[col_letter].width = max(max_len + 4, 12)

    wb.save(filepath)
    return filepath
