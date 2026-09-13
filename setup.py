# THIS FILE IS EXCLUSIVELY MAINTAINED by the project aedev.project_tpls v0.3.102
""" setup of python_playground playground: main project code file.. """
import pathlib
import sys
from typing import Any
import setuptools


print("SetUp " + __name__ + ": " + sys.executable + str(sys.argv) + f" {sys.path=}")

setup_kwargs: dict[str, Any] = {
    'author': 'AndiEcker',
    'author_email': 'aecker2@gmail.com',
    'classifiers': [
        'Development Status :: 3 - Alpha',
        'Natural Language :: English',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.12',
        'Topic :: Software Development',
        'Typing :: Typed',
    ],
    'description': 'python_playground playground: main project code file.',
    'extras_require': {
        'dev': [
            'aedev_project_tpls',
            'sphinx',
            'sphinx_rtd_theme',
            'sphinx_autodoc_typehints',
            'sphinx_paramlinks',
            'aedev_project_tpls',
            'aedev_base',
            'aedev_project_vars',
            'anybadge',
            'flake8',
            'mypy',
            'pylint',
            'pytest',
            'pytest-cov',
            'typing',
            'types-setuptools',
        ],
        'docs': [
            'sphinx',
            'sphinx_rtd_theme',
            'sphinx_autodoc_typehints',
            'sphinx_paramlinks',
            'aedev_project_tpls',
            'aedev_base',
            'aedev_project_vars',
        ],
        'tests': [
            'anybadge',
            'flake8',
            'mypy',
            'pylint',
            'pytest',
            'pytest-cov',
            'typing',
            'types-setuptools',
        ],
    },
    'install_requires': [
        'ae_base',
        'ae_system',
        'ae_updater',
        'ae_core',
        'ae_console',
        'ae_sys_core',
        'aedev_base',
        'aedev_project_vars',
        'nameisok',
        'packaging',
        'requests',
    ],
    'keywords': [
        'configuration',
        'development',
        'environment',
        'productivity',
    ],
    'license': 'GPL-3.0-or-later',
    'long_description': (pathlib.Path(__file__).parent / 'README.md').read_text(encoding='utf-8'),
    'long_description_content_type': 'text/markdown',
    'name': 'python_playground',
    'package_data': {
        '': [
            'ae_updater_moves/FStringEvalSuggestions.txt',
            'ae_updater_moves/python_playground.ini',
            'docs/features_and_examples.rst',
            'docs/Makefile',
            'docs/build_docs.sh',
            'docs/conf.py',
            'docs/index.rst',
            'docs/requirements.txt',
            'img/app_icon.jpg',
            'loc/de/Msg.txt',
            'loc/en/Msg.txt',
            'loc/es/Msg.txt',
        ],
    },
    'packages': [],
    'project_urls': {
        'Bug Tracker': 'https://gitlab.com/aedev-group/python_playground/-/issues',
        'Documentation': 'https://python_playground.readthedocs.io/en/latest/_autosummary/python_playground.html',
        'Repository': 'https://gitlab.com/aedev-group/python_playground',
        'Source': 'https://python_playground.readthedocs.io/en/latest/_modules/python_playground.html',
    },
    'python_requires': '>=3.12',
    'url': 'https://gitlab.com/aedev-group/python_playground',
    'version': '0.3.2',
    'zip_safe': False,
}

if __name__ == "__main__":
    setuptools.setup(**setup_kwargs)
    ...
