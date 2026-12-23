"""Refresh dates for actual HTML changes and run the final search checks."""
import subprocess

from google_focus import ROOT, finalize, git_pages, strip_focus


def changed_pages():
    def names(*args):
        return set(subprocess.check_output(['git', *args, '-z'], cwd=ROOT).decode().split('\0'))

    files = names('diff', 'HEAD', '--name-only') | names('ls-files', '--others', '--exclude-standard')
    paths = [name for name in files if name.endswith('index.html') and (ROOT / name).is_file()]
    old = git_pages(ROOT, 'HEAD', paths)
    return {ROOT / name for name in paths if name not in old
            or strip_focus(old[name]) != strip_focus((ROOT / name).read_bytes())}


if __name__ == '__main__':
    print(finalize(changed_pages()))
