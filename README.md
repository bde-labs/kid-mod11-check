A saved Norwegian KID is 4 to 25 digits whose last digit is fixed by weights 2 through 7 repeating from the right.

[![Checks](https://github.com/bde-labs/kid-mod11-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/kid-mod11-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/kid-mod11-check kid-mod11-check samples/clean.txt
pipx install git+https://github.com/bde-labs/kid-mod11-check
python3 -B -m kid_mod11_check samples/clean.txt
```

```text
kid-mod11-check 123456701123458
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one token. One trailing line feed is optional. The token is 4 to 25 ASCII digits. Weights 2, 3, 4, 5, 6, and 7 repeat from the right across every digit except the last. Whole products are added. The sum is divided by 11. Remainder 0 requires check digit 0. Remainder 1 is rejected. Any other remainder requires check digit 11 minus the remainder.

The published digits 12345670112345 have left-to-right weights 3, 2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, and 2. The products are 3, 4, 21, 24, 25, 24, 21, 0, 7, 6, 10, 12, 12, and 10. The sum is 179. The remainder is 3, and the check digit is 8.

A space, a hyphen, a letter, or any other non-digit is rejected. The tool does not remove grouping characters. It does not choose a payee length inside the 4-to-25 bound.

## Scope and non-goals

The tool reads one saved file or standard input. It does not calculate modulus 10, split a customer id from an invoice id, or read a service agreement. It does not accept weights that start at the left.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
