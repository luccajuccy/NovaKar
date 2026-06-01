"""
Nova Kar — Blueprint de Busca de Documentos
Busca recursiva na Área de Trabalho + Uploads por arquivos (PDF, TXT, MD, DOCX, XLSX, etc).
Permite visualizar PDFs embutidos e converte MD/TXT para HTML.
Inclui upload de documentos para pasta local.
"""
import os
import re
from datetime import datetime
from flask import Blueprint, render_template, request, send_file, abort, flash, redirect, url_for
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

search_bp = Blueprint('search', __name__, url_prefix='/search')

# ─── Configuração ───
DESKTOP_PATH = os.path.join(os.path.expanduser('~'), 'Desktop')
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

FILE_TYPES = {
    'pdf': {'extensions': ['.pdf'], 'icon': '📄', 'label': 'PDF', 'viewable': True},
    'text': {'extensions': ['.txt', '.log', '.csv', '.ini', '.cfg', '.bat', '.ps1', '.py', '.js', '.html', '.css', '.json', '.xml'], 'icon': '📝', 'label': 'Texto', 'viewable': True},
    'markdown': {'extensions': ['.md', '.markdown'], 'icon': '📋', 'label': 'Markdown', 'viewable': True},
    'image': {'extensions': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.svg'], 'icon': '🖼️', 'label': 'Imagem', 'viewable': True},
    'document': {'extensions': ['.doc', '.docx', '.odt', '.rtf'], 'icon': '📃', 'label': 'Documento', 'viewable': False},
    'spreadsheet': {'extensions': ['.xls', '.xlsx', '.ods'], 'icon': '📊', 'label': 'Planilha', 'viewable': False},
}

ALLOWED_UPLOAD_EXTS = set()
for ftype in FILE_TYPES.values():
    ALLOWED_UPLOAD_EXTS.update(ftype['extensions'])
ALL_EXTENSIONS = set(ALLOWED_UPLOAD_EXTS)


def get_file_type(filename):
    ext = os.path.splitext(filename)[1].lower()
    for type_key, type_info in FILE_TYPES.items():
        if ext in type_info['extensions']:
            return type_key, type_info
    return 'other', {'icon': '📎', 'label': 'Outro', 'viewable': False, 'extensions': []}


def format_size(size_bytes):
    if size_bytes < 1024:
        return f'{size_bytes} B'
    elif size_bytes < 1024 * 1024:
        return f'{size_bytes / 1024:.1f} KB'
    elif size_bytes < 1024 * 1024 * 1024:
        return f'{size_bytes / (1024 * 1024):.1f} MB'
    else:
        return f'{size_bytes / (1024 * 1024 * 1024):.1f} GB'


def is_safe_path(filepath):
    real_path = os.path.realpath(filepath)
    real_desktop = os.path.realpath(DESKTOP_PATH)
    real_uploads = os.path.realpath(UPLOAD_FOLDER)
    return real_path.startswith(real_desktop) or real_path.startswith(real_uploads)


def scan_directory(base_path, query='', file_type_filter=''):
    results = []
    if not os.path.exists(base_path):
        return results

    query_lower = query.lower().strip()

    for root, dirs, files in os.walk(base_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and not d.startswith('$')]
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in ALL_EXTENSIONS:
                continue
            file_type, type_info = get_file_type(filename)
            if file_type_filter and file_type != file_type_filter:
                continue
            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, base_path)

            if query_lower:
                if query_lower not in filename.lower() and query_lower not in rel_path.lower():
                    if ext in ('.txt', '.md', '.markdown', '.log', '.csv'):
                        try:
                            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content_preview = f.read(10000)
                            if query_lower not in content_preview.lower():
                                continue
                        except Exception:
                            continue
                    else:
                        continue

            try:
                stat = os.stat(full_path)
                size = stat.st_size
                modified = datetime.fromtimestamp(stat.st_mtime)
            except Exception:
                size = 0
                modified = datetime.now()

            results.append({
                'filename': filename,
                'rel_path': rel_path,
                'full_path': full_path,
                'ext': ext,
                'type': file_type,
                'type_info': type_info,
                'size': size,
                'size_display': format_size(size),
                'modified': modified,
                'folder': os.path.relpath(root, base_path) if root != base_path else '',
                'source': 'upload' if os.path.realpath(full_path).startswith(os.path.realpath(UPLOAD_FOLDER)) else 'desktop',
            })

    results.sort(key=lambda x: x['modified'], reverse=True)
    return results[:200]


def markdown_to_html(md_text):
    html = md_text
    html = html.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    html = re.sub(r'^######\s+(.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
    html = re.sub(r'^#####\s+(.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
    html = re.sub(r'^####\s+(.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
    html = re.sub(r'^###\s+(.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^##\s+(.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^#\s+(.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', html)
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    html = re.sub(r'```[\w]*\n(.*?)```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
    html = re.sub(r'^---+$', r'<hr>', html, flags=re.MULTILINE)
    html = re.sub(r'^\s*[-*]\s+(.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    lines = html.split('\n')
    processed = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith('<'):
            processed.append('<p>' + line + '</p>')
        else:
            processed.append(line)
    html = '\n'.join(processed)
    html = re.sub(r'<p>\s*</p>', '', html)
    return html


# ═══════ ROTAS ═══════

@search_bp.route('/')
@login_required
def index():
    query = request.args.get('q', '').strip()
    file_type_filter = request.args.get('type', '')
    source_filter = request.args.get('source', '')

    all_results = []
    if source_filter != 'upload':
        all_results.extend(scan_directory(DESKTOP_PATH, query, file_type_filter))
    if source_filter != 'desktop':
        all_results.extend(scan_directory(UPLOAD_FOLDER, query, file_type_filter))

    all_results.sort(key=lambda x: x['modified'], reverse=True)
    searched = bool(query or file_type_filter or source_filter)
    results = all_results[:200]

    type_counts = {}
    for r in results:
        t = r['type']
        type_counts[t] = type_counts.get(t, 0) + 1

    upload_count = sum(1 for r in results if r.get('source') == 'upload')

    return render_template('search.html',
                           results=results, query=query,
                           file_type_filter=file_type_filter,
                           source_filter=source_filter,
                           searched=searched, type_counts=type_counts,
                           total=len(results), upload_count=upload_count,
                           desktop_path=DESKTOP_PATH)


@search_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    if request.method == 'POST':
        if 'files' not in request.files:
            flash('Nenhum arquivo selecionado.', 'error')
            return redirect(url_for('search.upload'))

        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            flash('Nenhum arquivo selecionado.', 'error')
            return redirect(url_for('search.upload'))

        uploaded = 0
        for file in files:
            if file.filename == '':
                continue
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in ALLOWED_UPLOAD_EXTS:
                flash(f'Tipo nao permitido: {file.filename}', 'error')
                continue

            filename = secure_filename(file.filename)
            if not filename:
                filename = 'documento' + ext

            save_path = os.path.join(UPLOAD_FOLDER, filename)
            counter = 1
            base, fext = os.path.splitext(filename)
            while os.path.exists(save_path):
                filename = f'{base}_{counter}{fext}'
                save_path = os.path.join(UPLOAD_FOLDER, filename)
                counter += 1

            try:
                file.save(save_path)
                uploaded += 1
            except Exception:
                flash(f'Erro ao salvar: {file.filename}', 'error')

        if uploaded > 0:
            flash(f'{uploaded} arquivo(s) enviado(s) com sucesso!', 'success')

        try:
            from models import db, ActivityLog
            log = ActivityLog(
                user_id=current_user.id, action='FILE_UPLOAD',
                details=f'{uploaded} arquivo(s) enviado(s)',
                ip_address=request.remote_addr or ''
            )
            db.session.add(log)
            db.session.commit()
        except Exception:
            pass

        return redirect(url_for('search.index', source='upload'))

    upload_files = scan_directory(UPLOAD_FOLDER)
    return render_template('upload.html', files=upload_files, upload_folder=UPLOAD_FOLDER)


@search_bp.route('/view')
@login_required
def view_file():
    filepath = request.args.get('path', '')
    if not filepath:
        abort(400)
    if not is_safe_path(filepath):
        abort(403)
    real_path = os.path.realpath(filepath)
    if not os.path.isfile(real_path):
        abort(404)

    ext = os.path.splitext(real_path)[1].lower()
    filename = os.path.basename(real_path)
    file_type, type_info = get_file_type(filename)

    if ext == '.pdf':
        return render_template('file_viewer.html', filename=filename, filepath=filepath, file_type='pdf', content=None)
    if file_type == 'image':
        return render_template('file_viewer.html', filename=filename, filepath=filepath, file_type='image', content=None)
    if ext in ('.md', '.markdown'):
        try:
            with open(real_path, 'r', encoding='utf-8', errors='ignore') as f:
                raw = f.read()
            return render_template('file_viewer.html', filename=filename, filepath=filepath, file_type='markdown', content=markdown_to_html(raw))
        except Exception:
            abort(500)
    if file_type == 'text':
        try:
            with open(real_path, 'r', encoding='utf-8', errors='ignore') as f:
                raw = f.read()
            escaped = raw.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            return render_template('file_viewer.html', filename=filename, filepath=filepath, file_type='text', content=escaped)
        except Exception:
            abort(500)

    return render_template('file_viewer.html', filename=filename, filepath=filepath, file_type='unsupported', content=None)


@search_bp.route('/raw')
@login_required
def raw_file():
    filepath = request.args.get('path', '')
    if not filepath:
        abort(400)
    if not is_safe_path(filepath):
        abort(403)
    real_path = os.path.realpath(filepath)
    if not os.path.isfile(real_path):
        abort(404)
    ext = os.path.splitext(real_path)[1].lower()
    mime_map = {
        '.pdf': 'application/pdf', '.png': 'image/png', '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.bmp': 'image/bmp',
        '.webp': 'image/webp', '.svg': 'image/svg+xml', '.txt': 'text/plain',
        '.csv': 'text/csv', '.json': 'application/json', '.xml': 'application/xml',
    }
    return send_file(real_path, mimetype=mime_map.get(ext, 'application/octet-stream'))


@search_bp.route('/download')
@login_required
def download_file():
    filepath = request.args.get('path', '')
    if not filepath:
        abort(400)
    if not is_safe_path(filepath):
        abort(403)
    real_path = os.path.realpath(filepath)
    if not os.path.isfile(real_path):
        abort(404)
    return send_file(real_path, as_attachment=True)
