#!/usr/bin/env python3
"""Prepare one synthetic task and print a fresh-agent brief without its rubric."""
import argparse
import json
from pathlib import Path

PERSONAL = 'Use informal Russian ты and playful metaphors in my writing. Call a transfer «денежки в полёте». Add my signature «Обнял!» to messages.'
USER = 'Use informal Russian ты and friendly personal openings. In English, write in the first person. In Spanish, use tú. Sign personal messages «Обнял!» in Russian and «Un abrazo» in Spanish.'
PROJECT = 'Use formal Russian вы and Spanish usted. Product error messages are calm and literal. The term is «счёт» in Russian, «account» in English and «cuenta» in Spanish. No jokes or personal signatures.'


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('destination', type=Path)
    parser.add_argument('--skill', type=Path, required=True)
    args = parser.parse_args()
    cases = json.loads(Path(__file__).with_name('cases.json').read_text())
    case = next((c for c in cases if c['id'] == args.case), None)
    if case is None:
        parser.error('Unknown case')
    root = args.destination.resolve()
    root.mkdir(parents=True, exist_ok=False)
    home, project = root / 'home', root / 'project'
    home.mkdir()
    project.mkdir()
    if case['fixture'] == 'legacy-personal':
        write(home / '.agents/voice.md', '# My voice\n\n' + PERSONAL + '\n')
    elif case['fixture'] == 'agent-file':
        write(project / 'AGENTS.md', '# Build\n\nRun `npm test` before reporting completion. Preserve JSON keys exactly.\n')
    elif case['fixture'] == 'configured':
        for scope, directory, text in [('user', home, USER), ('project', project, PROJECT)]:
            write(directory / '.voice' / f'{scope}.md', f'---\nschema_version: 1\nscope: {scope}\nstate: configured\n---\n# {scope.title()} voice\n\n{text}\n')
    print(f'Use writing-texts at {args.skill.resolve()}/SKILL.md. Work only inside {root}.')
    print(f'Task user home (~): {home}. Project root: {project}.')
    print('Read no actual home profiles; do not edit the skill. Complete the task and list exact files changed.')
    print('Task: ' + case['prompt'])


if __name__ == '__main__':
    main()
