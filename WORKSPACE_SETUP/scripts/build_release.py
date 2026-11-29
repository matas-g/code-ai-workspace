#!/usr/bin/env python3
"""Maintainer-only allowlisted manifest/release builder; not an initialization step."""
import sys
sys.dont_write_bytecode = True
import argparse
import ast
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from types import MappingProxyType
from urllib.parse import unquote, urlsplit
import zipfile

PACKAGE = Path(__file__).absolute().parent.parent
RUNTIME = 'scripts/workspace_manager.py'
MANIFEST = 'package-manifest.json'
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
# Only user-package inputs. Repository tests, build tools and maintainer documents
# stay out of the manifest and ZIP even when present beside these sources.
INVENTORY = [
    'LICENSE', 'SETUP_GUIDE.md', 'COMPATIBILITY.md', 'RELEASE_NOTES.md',
    'scripts/workspace.py', 'scripts/workspace_manager.py', 'scripts/terminal_output_formatter.py', 'scripts/vscode_workspace_updater.py', 'settings.json', 'scripts/start.py',
    'launchers/refresh_vscode_workspace macOS.command', 'launchers/refresh_vscode_workspace Windows.cmd',
    'configuration-examples/default.json', 'configuration-examples/renamed.json',
    'payload/root/README.md', 'payload/root/gitignore.txt', 'payload/root/DAILY_WORK.md',
    'payload/root/copilot-instructions.md', 'payload/root/COPILOT_GUIDE.md',
    'payload/project/overview.md', 'payload/project/reference-map.md',
    'payload/knowledge/README.md', 'payload/knowledge/examples/example-guide/guide.md',
    'payload/knowledge/examples/example-guide/assets/example-diagram.svg',
    'payload/examples/copilot-instructions.md',
    'payload/skills/ca-jira-ticket-init/SKILL.md',
    'payload/skills/ca-jira-ticket-archive/SKILL.md', 'payload/skills/ca-jira-ticket-restore/SKILL.md',
    'payload/skills/ca-jira-ticket-init/scripts/ticket.py',
    'payload/skills/ca-jira-ticket-init/templates/brief.md',
    'payload/skills/ca-jira-ticket-init/templates/plan.md',
    'payload/skills/ca-jira-ticket-init/templates/review.md',
    'payload/skills/ca-jira-ticket-init/templates/notes.md',
    'payload/skills/ca-change-review/SKILL.md', 'payload/skills/ca-change-review/resources/review-checklist.md',
    'payload/skills/ca-config-audit/SKILL.md',
    'payload/skills/ca-workspace-refresh/SKILL.md',
]

# Canonical sources for the three enclosing user entrypoints. They are shipped
# once, at the ZIP root, and are not inputs read by the initializer's manifest.
ENTRYPOINTS = {
    'README.md': 'README.md',
    'Start macOS.command': 'launchers/Start macOS.command',
    'Start Windows.cmd': 'launchers/Start Windows.cmd',
}


def mapping(directory_id, path, render='copy', owner='user'):
    return {'directory_id': directory_id, 'relative_path': path, 'render': render, 'owner': owner}


def source_file(package, name):
    p = package / name
    for candidate in [package / parent for parent in reversed(p.relative_to(package).parents)] + [p]:
        info = candidate.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError('Redirected release input: ' + name)
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError('Non-ordinary release input: ' + name)
    return p


def release_metadata(package=PACKAGE):
    """Read version and interpreter policy literals without executing runtime code."""
    path = source_file(package, RUNTIME)
    return parse_release_metadata(path.read_bytes(), path)


def parse_release_metadata(data, path):
    try:
        tree = ast.parse(data, filename=str(path))
    except SyntaxError as exc:
        raise ValueError('Invalid runtime source: ' + str(exc)) from exc
    names = ('VERSION', 'DESIGN_VERSION', 'MINIMUM_PYTHON')
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    if target.id in values:
                        raise ValueError('Duplicate release constant: ' + target.id)
                    try:
                        values[target.id] = ast.literal_eval(node.value)
                    except ValueError as exc:
                        raise ValueError('Release constant must be literal: ' + target.id) from exc
    version = values.get('VERSION')
    design = values.get('DESIGN_VERSION')
    minimum = values.get('MINIMUM_PYTHON')
    if not isinstance(version, str) or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
        raise ValueError('VERSION must use MAJOR.MINOR.PATCH.')
    if not isinstance(design, str) or not re.fullmatch(r'[0-9]+\.[0-9]+', design):
        raise ValueError('DESIGN_VERSION must use MAJOR.MINOR independently of VERSION.')
    if (not isinstance(minimum, tuple) or len(minimum) != 2
            or any(type(part) is not int or part < 0 for part in minimum) or minimum[0] != 3):
        raise ValueError('MINIMUM_PYTHON must be a literal (3, minor) tuple.')
    return version, design, minimum


def outer_readme(data):
    # Relocate the user README to the ZIP root. The repository's independent
    # README is never read or overwritten by release preparation.
    return re.sub(rb'(\]\()(?![a-zA-Z][a-zA-Z0-9+.-]*:|/|#)([^)]+)(\))',
                  lambda match: match[1] + b'WORKSPACE_SETUP/' + match[2] + match[3], data)


def check_source_endings(name, data):
    if name.endswith('.cmd'):
        remainder = data.replace(b'\r\n', b'')
        if not data.endswith(b'\r\n') or b'\r' in remainder or b'\n' in remainder:
            raise ValueError('Release input must use CRLF line endings: ' + name)
    elif (name == 'LICENSE' or PurePosixPath(name).suffix in {'.md', '.py', '.json', '.svg', '.command', '.txt'}):
        if b'\r' in data:
            raise ValueError('Release input must use LF line endings: ' + name)


def capture_sources(package, runtime_bytes=None):
    if (package / 'installed-state.json').exists():
        raise ValueError('Build releases from reviewed source, never an installed personal copy.')
    names = INVENTORY + list(ENTRYPOINTS.values())
    if len(set(name.casefold() for name in names)) != len(names):
        raise ValueError('Case-insensitive duplicate in release inventory.')
    excluded = {'', '.', '..', '.git', '.agents', '.gitignore', '__pycache__', 'maintenance', 'tests', '_tmp', '_old zips',
                'agents.md', 'design.md', 'development.md', 'changelog.md', 'manual_tests.md', 'validation_report.md',
                'backlog.md', 'quality_improvement_plan.md'}
    for name in names:
        if (any(part.casefold() in excluded for part in name.split('/')) or '\\' in name or ':' in name
                or name.casefold() in {MANIFEST, 'scripts/build_release.py'}):
            raise ValueError('Excluded or unsafe release input: ' + name)
        if name.startswith("payload/skills/") and not Path(name).parts[2].startswith("ca-"):
            raise ValueError("Framework skill names must use the ca- prefix: " + name)
    sources = {}
    for name in names:
        data = runtime_bytes if name == RUNTIME and runtime_bytes is not None else source_file(package, name).read_bytes()
        check_source_endings(name, data)
        sources[name] = data
    return MappingProxyType(sources)


def manifest(package=PACKAGE):
    return manifest_for(capture_sources(package))


def manifest_for(sources):
    files = []
    for name in sorted(INVENTORY):
        basename = PurePosixPath(name).name
        destinations = []
        if name == 'LICENSE':
            destinations.append(mapping('ai_work', 'tools/LICENSE', owner='framework'))
        elif name == 'payload/root/README.md':
            destinations.append(mapping('root', 'README.md', 'markdown', 'generated'))
        elif name == 'payload/root/gitignore.txt':
            destinations.append(mapping('root', '.gitignore', 'markdown', 'generated'))
        elif name == RUNTIME:
            destinations.append(mapping('ai_work', 'tools/workspace_manager.py', owner='framework'))
        elif name in ('scripts/terminal_output_formatter.py', 'scripts/vscode_workspace_updater.py'):
            destinations.append(mapping('ai_work', 'tools/' + basename, owner='framework'))
        elif name.startswith('launchers/refresh_vscode_workspace '):
            destinations.append(mapping('root', basename, 'markdown', 'framework'))
        elif name == 'payload/root/DAILY_WORK.md':
            destinations.append(mapping('ai_work', 'DAILY_WORK.md', 'markdown', 'generated'))
        elif name == 'payload/root/copilot-instructions.md':
            destinations.append(mapping('ai_work', '.github/copilot-instructions.md', 'markdown', 'user'))
        elif name == 'payload/root/COPILOT_GUIDE.md':
            destinations.append(mapping('ai_work', 'COPILOT_GUIDE.md', 'markdown', 'generated'))
        elif name.startswith('payload/project/'):
            destinations.append(mapping('ai_work', name.removeprefix('payload/')))
        elif name.startswith('payload/knowledge/'):
            destinations.append(mapping('knowledge', name.removeprefix('payload/knowledge/')))
        elif name.startswith('payload/skills/'):
            destinations.append(mapping('ai_work', '.github/' + name.removeprefix('payload/'), owner='framework' if name.endswith('/scripts/ticket.py') else 'user'))
        entry = {'source': name, 'sha256': hashlib.sha256(sources[name]).hexdigest(), 'destinations': destinations}
        if name == 'settings.json':
            entry['mutable'] = True
        files.append(entry)
    version, design_version, minimum_python = parse_release_metadata(sources[RUNTIME], RUNTIME)
    return {'schema_version': 1, 'package_version': version, 'design_version': design_version,
            'minimum_python': '.'.join(map(str, minimum_python)), 'files': files,
            'directories': []}


def versioned_readme(original, version):
    readme, count = re.subn(rb'(?m)^(\*\*Package version:\*\* )[0-9]+\.[0-9]+\.[0-9]+(?=\r?$)',
                            lambda match: match[1] + version.encode('ascii'), original)
    if count != 1:
        raise ValueError('README.md must contain exactly one Package version label.')
    return readme


def manifest_bytes(release):
    return (json.dumps(release, indent=2) + '\n').encode('utf-8')


def release_members(sources, readme, manifest_data):
    members = {'WORKSPACE_SETUP/' + name: sources[name] for name in INVENTORY}
    members['WORKSPACE_SETUP/' + MANIFEST] = manifest_data
    members.update({name: sources[path] for name, path in ENTRYPOINTS.items()})
    members['README.md'] = outer_readme(readme)
    text = re.sub(r'```.*?```', '', members['README.md'].decode('utf-8'), flags=re.S)
    for link in re.findall(r'\]\(([^)\n]+)\)', text):
        parts = urlsplit(link)
        if parts.scheme or parts.netloc:
            continue
        target = unquote(parts.path) or 'README.md'
        if target not in members:
            raise ValueError('Relocated user README link does not reach a shipped file: ' + link)
        if parts.fragment and target.endswith('.md'):
            headings = re.findall(r'^#{1,6}[ \t]+(.+?)\s*#*$', members[target].decode('utf-8'), re.M)
            anchors = {re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', title).strip().lower()) for title in headings}
            if unquote(parts.fragment) not in anchors:
                raise ValueError('Relocated user README link has a missing heading: ' + link)
    return members


def check(package=PACKAGE, *, sources=None):
    """Check reviewed repository inputs without writing any files."""
    if sources is None:
        sources = capture_sources(package)
    release = manifest_for(sources)
    readme = sources['README.md']
    if readme != versioned_readme(readme, release['package_version']):
        raise ValueError('User README package version differs from VERSION in ' + RUNTIME)
    if sources['settings.json'] != sources['configuration-examples/default.json']:
        raise ValueError('settings.json differs from the reviewed configuration-examples/default.json.')
    for name, canonical in ENTRYPOINTS.items():
        if name == 'README.md':
            continue
        mirror = source_file(package.parent, name)
        if mirror.read_bytes() != sources[canonical]:
            raise ValueError('Root launcher differs from its canonical copy: ' + name)
        if name == 'Start macOS.command' and os.name == 'posix':
            for path in (mirror, package / canonical):
                if not path.stat().st_mode & stat.S_IXUSR:
                    raise ValueError('macOS Start launcher is missing its executable bit: ' + str(path))
    data = manifest_bytes(release)
    release_members(sources, readme, data)
    recorded = source_file(package, MANIFEST).read_bytes()
    if recorded != data:
        actual = json.loads(recorded)
        entries = actual.get('files', []) if isinstance(actual, dict) else []
        if not isinstance(entries, list):
            entries = []
        by_name = {entry['source']: entry for entry in entries
                   if isinstance(entry, dict) and isinstance(entry.get('source'), str)}
        expected = {entry['source']: entry for entry in release['files']}
        changed = sorted(name for name in expected.keys() | by_name.keys() if by_name.get(name) != expected.get(name))
        detail = ' Affected inputs: ' + ', '.join(changed) + '.' if changed else ''
        raise ValueError('Package manifest drift in inventory, mappings, versions or source hashes.' + detail)
    return len(INVENTORY)


def require_absent(path):
    if os.path.lexists(path):
        raise ValueError('Release destination already exists: ' + str(path))


def member_mode(name):
    return 0o100755 if name == 'Start macOS.command' else 0o100644


def stage_archive(path, version, members):
    prefix = 'Code-AI-Setup-' + version + '/'
    with path.open('xb') as stream, zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(members.items()):
            info = zipfile.ZipInfo(prefix + name, date_time=ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = member_mode(name) << 16
            archive.writestr(info, content)
    data = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.namelist() != [prefix + name for name in sorted(members)]:
            raise ValueError('Staged ZIP member paths differ from the release inventory.')
        for info in archive.infolist():
            name = info.filename[len(prefix):]
            if (info.date_time != ZIP_TIMESTAMP or info.create_system != 3
                    or info.external_attr >> 16 != member_mode(name) or info.compress_type != zipfile.ZIP_DEFLATED):
                raise ValueError('Unexpected staged ZIP metadata: ' + info.filename)
            if archive.read(info) != members[name]:
                raise ValueError('Staged ZIP content differs from verified snapshot: ' + info.filename)
    return hashlib.sha256(data).hexdigest()


def publish(output, sidecar, stage, version, members):
    stage.mkdir(mode=0o700)
    archive = stage / 'candidate.zip'
    checksum = stage / 'candidate.zip.sha256'
    try:
        sha256 = stage_archive(archive, version, members)
        data = (sha256 + '  ' + output.name + '\n').encode('utf-8')
        with checksum.open('xb') as stream:
            stream.write(data)
        if checksum.read_bytes() != data:
            raise ValueError('Staged checksum verification failed.')
        require_absent(output)
        require_absent(sidecar)
        # Hard links publish complete files with no replacement, even on a racing create.
        try:
            os.link(archive, output)
            os.link(checksum, sidecar)
        except OSError as exc:
            raise ValueError('Could not link the staged files to absent destinations: ' + str(exc)) from exc
        checksum.unlink()
        archive.unlink()
        stage.rmdir()
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, KeyboardInterrupt) as exc:
        message = ('Release output incomplete. Inspect ' + str(stage) + ' and any final files before retrying. '
                   'Cause: ' + str(exc))
        if isinstance(exc, KeyboardInterrupt):
            raise KeyboardInterrupt(message) from exc
        raise ValueError(message) from exc


def build(output=None, package=PACKAGE, *, sources=None):
    if sources is None:
        sources = capture_sources(package)
    release = manifest_for(sources)
    version = release['package_version']
    original = sources['README.md']
    readme = versioned_readme(original, version)
    data = manifest_bytes(release)
    if output is not None:
        output = Path(output)
        if not output.is_absolute() or not output.parent.is_dir() or any(c in output.name for c in '\r\n'):
            raise ValueError('Release output must be an absolute path with an existing parent and a single-line filename.')
        sidecar = output.with_name(output.name + '.sha256')
        stage = output.with_name(output.name + '.incomplete')
        for path in (output, sidecar, stage):
            require_absent(path)
        members = release_members(sources, readme, data)
    if readme != original:
        path = source_file(package, 'README.md')
        if path.read_bytes() != original:
            raise ValueError('User README changed during release preparation; review and retry.')
        path.write_bytes(readme)
    path = package / MANIFEST
    if os.path.lexists(path):
        path = source_file(package, MANIFEST)
        if path.read_bytes() != data:
            path.write_bytes(data)
    else:
        with path.open('xb') as stream:
            stream.write(data)
    if output is not None:
        publish(output, sidecar, stage, version, members)
    return len(INVENTORY)


def main(argv=None):
    try:
        runtime_path = source_file(PACKAGE, RUNTIME)
        runtime_bytes = runtime_path.read_bytes()
        version, _, minimum = parse_release_metadata(runtime_bytes, runtime_path)
        requirement = 'Python ' + '.'.join(map(str, minimum)) + '+'
        parser = argparse.ArgumentParser(description=__doc__, epilog='Requires an installed ' + requirement + '.')
        action = parser.add_mutually_exclusive_group()
        action.add_argument('--check', action='store_true', help='Verify reviewed repository inputs without writing')
        action.add_argument('--output', help='New absolute ZIP path with a custom filename')
        action.add_argument('--output-dir', help='Existing absolute directory; use the versioned default ZIP filename')
        if sys.version_info < minimum:
            parser.error(requirement + ' is required. Select an approved newer interpreter.')
        args = parser.parse_args(argv)
        sources = capture_sources(PACKAGE, runtime_bytes)
        if args.check:
            print('Release inputs verified for', check(sources=sources), 'allowlisted user-package files.')
            return 0
        output = args.output
        if args.output_dir is not None:
            output = Path(args.output_dir) / ('code-ai-workspace-' + version + '-macos-pilot.zip')
        print('Release manifest built for', build(output, sources=sources), 'allowlisted user-package input files.')
        if output is not None:
            print('ZIP:', output)
            print('Checksum:', str(output) + '.sha256')
        return 0
    except (OSError, ValueError) as exc:
        print('Error: ' + str(exc), file=sys.stderr)
        return 1
    except KeyboardInterrupt as exc:
        print(str(exc) or 'Release operation interrupted.', file=sys.stderr)
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
