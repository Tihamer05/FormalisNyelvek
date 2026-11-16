import argparse
import re
from collections import Counter

from project.problem import Problem

LOG_LINE_RE = re.compile(
    r'^(\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2}\.\d{3})\s+(\d+)\s+(\d+)\s+([VDIWEFS])\s+([^:]+):\s*(.*)$'
)


class RgxProblem(Problem):
    """Regex-based analysis of Android logcat files (--rgx 1..5)."""

    def initialize_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument('--rgx', type=int, help='Regex task number (1-5)')

    def is_chosen_problem(self, args):
        return args.rgx is not None

    def run(self, args):
        with open(args.input, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()

        task = args.rgx
        if task == 1:
            result = self._task_1(lines)
        elif task == 2:
            result = self._task_2(lines)
        elif task == 3:
            result = self._task_3(lines)
        elif task == 4:
            result = self._task_4(lines)
        elif task == 5:
            result = self._task_5(lines)
        else:
            raise ValueError(f"Unknown --rgx task: {task}")

        with open(args.output, 'w', encoding='utf-8') as f:
            f.write('\n'.join(result) + '\n')

    @staticmethod
    def _count_matching(lines, pattern: str) -> int:
        compiled = re.compile(pattern)
        return sum(1 for line in lines if compiled.search(line))

    def _task_1(self, lines):
        patterns = [
            r'^10-15\b',
            r'^\d{2}-\d{2}\s+10:18:51\b',
            r'^\d{2}-\d{2}\s+10:\d{2}:51\b',
            r'lowmemorykiller',
            r'^\d{2}-\d{2}\s+10:18:51\b.*lowmemorykiller',
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+E\s',
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+[WE]\s.*denied',
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+[WE]\s.*Error',
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+[WE]\s.*\.java',
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+[WE]\s.*java\.',
        ]
        return [str(self._count_matching(lines, p)) for p in patterns]

    def _task_2(self, lines):
        error_re = re.compile(r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+E\s')
        java_re = re.compile(r'\b([A-Za-z0-9_$]+\.java)\b')
        results = []
        for line in lines:
            if error_re.search(line):
                results.extend(java_re.findall(line))
        return results

    def _task_3(self, lines):
        seen = set()
        pids = []
        for line in lines:
            m = LOG_LINE_RE.match(line)
            if m:
                pid = m.group(3)
                if pid not in seen:
                    seen.add(pid)
                    pids.append(pid)
        return pids

    def _task_4(self, lines):
        error_counts = Counter()
        for line in lines:
            m = LOG_LINE_RE.match(line)
            if m and m.group(5) == 'E':
                error_counts[m.group(3)] += 1
        top_pid, count = error_counts.most_common(1)[0]
        return [f"PID={top_pid} ({count} errors)"]

    def _task_5(self, lines):
        count = self._count_matching(
            lines,
            r'^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+(\d+)\s+\1\s+E\s',
        )
        return [str(count)]
