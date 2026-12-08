# Отчёт статического анализа



# После исправлений: обязательная цепочка

## Black

Команда: `black --check --diff src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'black'
```



## Flake8

Команда: `flake8 src --extend-ignore=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Cognitive complexity

Команда: `flake8 src --max-cognitive-complexity=7 --select=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Pyrefly

Команда: `pyrefly check`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'pyrefly'
```



## Vulture

Команда: `vulture src vulture_whitelist.py`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'vulture'
```



## Bandit

Команда: `bandit -r src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'bandit'
```



## Pytest

Команда: `python -m pytest -q`

Код возврата: **0**

```text
........................................................................ [ 88%]
.........                                                                [100%]
81 passed in 6.29s
```



# Дополнительный диагностический анализ tests

## Vulture tests

Команда: `vulture tests`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'vulture'
```



## Bandit tests

Команда: `bandit -r tests`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'bandit'
```



# Результат обязательной цепочки

FAILED

# До исправлений (снимок оригинального src)

## Compile original src

Команда: `python -m compileall -q src`

Код возврата: **1**

```text
*** Error compiling 'src/ru/hse/client/AccountManager.py'...
Sorry: IndentationError: unindent does not match any outer indentation level (AccountManager.py, line 117)
```



## Black

Команда: `black --check --diff src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'black'
```



## Flake8

Команда: `flake8 src --extend-ignore=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Cognitive complexity

Команда: `flake8 src --max-cognitive-complexity=7 --select=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Pyrefly

Команда: `pyrefly check`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'pyrefly'
```



## Vulture

Команда: `vulture src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'vulture'
```



## Bandit

Команда: `bandit -r src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'bandit'
```



# До рефакторинга: устранён только синтаксический блокер

## Black

Команда: `black --check --diff src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'black'
```



## Flake8

Команда: `flake8 src --extend-ignore=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Cognitive complexity

Команда: `flake8 src --max-cognitive-complexity=7 --select=CCR001`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'flake8'
```



## Pyrefly

Команда: `pyrefly check`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'pyrefly'
```



## Vulture

Команда: `vulture src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'vulture'
```



## Bandit

Команда: `bandit -r src`

Код возврата: **127**

```text
[Errno 2] No such file or directory: 'bandit'
```


