import hashlib
import os
from pathlib import Path
import subprocess
import unittest
from unittest import mock

from kid_mod11_check.cli import CYCLE, judge, main

ROOT = Path(__file__).resolve().parent.parent
USAGE = b"usage: kid-mod11-check <file>\n"
HELP = b"kid-mod11-check <file>\nCheck one saved Norwegian KID using modulus 11.\n"


class CliTests(unittest.TestCase):
    def run_cli(self, *args, module="kid_mod11_check.cli", data=None):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT,
                              input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_process(self, result, code, stdout, stderr=b""):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, stdout, stderr))

    def assert_pass(self, raw):
        token = raw[:-1] if raw.endswith(b"\n") else raw
        self.assertEqual(judge(raw), (0, b"kid-mod11-check " + token + b"\n"))

    def assert_error(self, raw, error):
        self.assertEqual(judge(raw), (1, b"error " + error + b"\n"))

    def test_published_products(self):
        self.assertEqual(CYCLE, (2, 3, 4, 5, 6, 7))
        body = b"12345670112345"
        weights = tuple(CYCLE[i % 6] for i in reversed(range(len(body))))
        products = tuple((digit - 48) * weight for digit, weight in zip(body, weights))
        self.assertEqual(weights, (3, 2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2))
        self.assertEqual(products, (3, 4, 21, 24, 25, 24, 21, 0, 7, 6, 10, 12, 12, 10))
        self.assertEqual(sum(products), 179)

    def test_published_pass(self):
        self.assert_pass(b"123456701123458\n")

    def test_published_pass_without_lf(self):
        self.assert_pass(b"123456701123458")

    def test_published_mod10_bad_check(self):
        self.assert_error(b"123456701123453\n", b"bad-check")

    def test_left_aligned_bad_check(self):
        self.assert_error(b"123456701123457\n", b"bad-check")

    def test_remainder_zero_short_pass(self):
        self.assert_pass(b"1090")

    def test_remainder_zero_zeros_pass(self):
        self.assert_pass(b"0000")

    def test_remainder_zero_zeros_bad_check(self):
        self.assert_error(b"0001", b"bad-check")

    def test_remainder_one_other_body(self):
        self.assert_error(b"0060", b"bad-check")

    def test_remainder_two_pass(self):
        self.assert_pass(b"0019")

    def test_remainder_two_bad_check(self):
        self.assert_error(b"0010", b"bad-check")

    def test_remainder_three_pass(self):
        self.assert_pass(b"0078")

    def test_remainder_three_bad_check(self):
        self.assert_error(b"0079", b"bad-check")

    def test_remainder_four_pass(self):
        self.assert_pass(b"0027")

    def test_remainder_four_bad_check(self):
        self.assert_error(b"0028", b"bad-check")

    def test_remainder_five_pass(self):
        self.assert_pass(b"0086")

    def test_remainder_five_bad_check(self):
        self.assert_error(b"0087", b"bad-check")

    def test_remainder_six_pass(self):
        self.assert_pass(b"0035")

    def test_remainder_six_bad_check(self):
        self.assert_error(b"0036", b"bad-check")

    def test_remainder_seven_pass(self):
        self.assert_pass(b"0094")

    def test_remainder_seven_bad_check(self):
        self.assert_error(b"0095", b"bad-check")

    def test_remainder_eight_pass(self):
        self.assert_pass(b"0043")

    def test_remainder_eight_bad_check(self):
        self.assert_error(b"0044", b"bad-check")

    def test_remainder_nine_pass(self):
        self.assert_pass(b"0132")

    def test_remainder_nine_bad_check(self):
        self.assert_error(b"0133", b"bad-check")

    def test_remainder_ten_pass(self):
        self.assert_pass(b"0051")

    def test_remainder_ten_bad_check(self):
        self.assert_error(b"0052", b"bad-check")

    def test_full_cycle_pass(self):
        self.assert_pass(b"0000019")

    def test_full_cycle_left_start_bad_check(self):
        self.assert_error(b"0000014", b"bad-check")

    def test_weight_restart_pass(self):
        self.assert_pass(b"01000004")

    def test_weight_restart_left_start_bad_check(self):
        self.assert_error(b"01000008", b"bad-check")

    def test_max_length_rem2_pass(self):
        self.assert_pass(b"0" * 23 + b"19")

    def test_max_length_bad_check(self):
        self.assert_error(b"0" * 24 + b"1", b"bad-check")

    def test_empty_bad_length(self):
        self.assert_error(b"", b"bad-length")

    def test_lone_lf_bad_length(self):
        self.assert_error(b"\n", b"bad-length")

    def test_three_digits_bad_length(self):
        self.assert_error(b"109\n", b"bad-length")

    def test_two_digits_bad_length(self):
        self.assert_error(b"00\n", b"bad-length")

    def test_one_digit_bad_length(self):
        self.assert_error(b"0\n", b"bad-length")

    def test_twenty_six_digits_bad_length(self):
        self.assert_error(b"0" * 26, b"bad-length")

    def test_sixty_four_digits_bad_length(self):
        self.assert_error(b"1" * 64, b"bad-length")

    def test_sixty_four_plus_lf_too_large(self):
        self.assert_error(b"1" * 64 + b"\n", b"too-large")

    def test_sixty_five_digits_too_large(self):
        self.assert_error(b"1" * 65, b"too-large")

    def test_sixty_five_spaces_too_large(self):
        self.assert_error(b" " * 65, b"too-large")

    def test_space_bad_char(self):
        self.assert_error(b"1234 56701123458\n", b"bad-char")

    def test_grouped_spaces_bad_char(self):
        self.assert_error(b"1234 5670 1123458\n", b"bad-char")

    def test_hyphen_bad_char(self):
        self.assert_error(b"123456701123458-\n", b"bad-char")

    def test_letter_bad_char(self):
        self.assert_error(b"12345670112345A\n", b"bad-char")

    def test_minus_bad_char(self):
        self.assert_error(b"104-\n", b"bad-char")

    def test_short_with_space_bad_char(self):
        self.assert_error(b"10 9\n", b"bad-char")

    def test_second_lf_bad_char(self):
        self.assert_error(b"1090\n\n", b"bad-char")

    def test_crlf_bad_char(self):
        self.assert_error(b"1090\r\n", b"bad-char")

    def test_bare_cr_bad_char(self):
        self.assert_error(b"1090\r", b"bad-char")

    def test_fullwidth_digit_bad_char(self):
        self.assert_error("\uFF11090".encode("utf-8"), b"bad-char")

    def test_nul_bad_char(self):
        self.assert_error(b"1090\x00", b"bad-char")

    def test_remainder_one_all_endings(self):
        for digit in b"0123456789":
            with self.subTest(digit=digit):
                self.assert_error(b"104" + bytes([digit]), b"bad-check")

    def test_max_length_zeros_pass(self):
        raw = b"0" * 25 + b"\n"
        self.assert_pass(raw)
        self.assertEqual(hashlib.md5(judge(raw)[1]).hexdigest(), "c361f2376d9f49a02ef74bb81da618b3")

    def test_no_args_usage(self):
        self.assert_process(self.run_cli(), 2, b"", USAGE)

    def test_two_paths_usage(self):
        self.assert_process(self.run_cli("samples/clean.txt", "samples/failing.txt"), 2, b"", USAGE)
        with mock.patch("os.lstat") as stat, mock.patch("os.open") as opened, mock.patch("sys.stderr") as err:
            self.assertEqual(main(["samples/clean.txt", "samples/failing.txt"]), 2)
            stat.assert_not_called()
            opened.assert_not_called()
            err.buffer.write.assert_called_once_with(USAGE)

    def test_unknown_flag_usage(self):
        self.assert_process(self.run_cli("--nope"), 2, b"", USAGE)

    def test_double_dash_usage(self):
        self.assert_process(self.run_cli("--"), 2, b"", USAGE)

    def test_short_unknown_usage(self):
        self.assert_process(self.run_cli("-n"), 2, b"", USAGE)

    def test_newline_in_flag_usage(self):
        self.assert_process(self.run_cli("-\n"), 2, b"", USAGE)

    def test_help_short(self):
        self.assert_process(self.run_cli("-h"), 0, HELP)

    def test_help_long(self):
        self.assert_process(self.run_cli("--help"), 0, HELP)

    def test_help_with_path_is_usage(self):
        self.assert_process(self.run_cli("-h", "samples/clean.txt"), 2, b"", USAGE)

    def test_dash_stdin_clean(self):
        self.assert_process(self.run_cli("-", data=b"123456701123458\n"), 0, b"kid-mod11-check 123456701123458\n")

    def test_module_main_usage(self):
        self.assert_process(self.run_cli(module="kid_mod11_check"), 2, b"", USAGE)

    def test_module_cli_usage(self):
        self.assert_process(self.run_cli(module="kid_mod11_check.cli"), 2, b"", USAGE)

    def test_missing_path_unreadable(self):
        self.assert_process(self.run_cli("samples/missing.txt"), 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_process(self.run_cli("tests"), 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_process(self.run_cli(".git"), 1, b"error unreadable\n")

    def test_clean_sample_stdout(self):
        result = self.run_cli("samples/clean.txt")
        self.assert_process(result, 0, b"kid-mod11-check 123456701123458\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "6e54e34b0714c643376239d0efb61839")

    def test_failing_sample_stdout(self):
        result = self.run_cli("samples/failing.txt")
        self.assert_process(result, 1, b"error bad-check\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "de7b50bd37fe82697068743acd95f631")

    def test_symlink_does_not_open(self):
        with mock.patch("os.lstat") as stat, mock.patch("os.open") as opened, mock.patch("sys.stdout") as out:
            stat.return_value.st_mode = 0o120777
            self.assertEqual(main(["link"]), 1)
            opened.assert_not_called()
            out.buffer.write.assert_called_once_with(b"error symlink\n")

    def test_open_oserror_unreadable(self):
        with mock.patch("os.lstat") as stat, mock.patch("os.open", side_effect=PermissionError), mock.patch("sys.stdout") as out:
            stat.return_value.st_mode = 0o100644
            self.assertEqual(main(["file"]), 1)
            out.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_read_oserror_unreadable(self):
        with mock.patch("os.lstat") as stat, mock.patch("os.open", return_value=42), mock.patch("os.read", side_effect=IsADirectoryError), mock.patch("os.close") as close, mock.patch("sys.stdout") as out:
            stat.return_value.st_mode = 0o100644
            self.assertEqual(main(["file"]), 1)
            close.assert_called_once_with(42)
            out.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_regular_gitdir_file_is_bad_char(self):
        with mock.patch("os.lstat") as stat, mock.patch("os.open", return_value=42), mock.patch("os.read", return_value=b"gitdir: unused\n") as read, mock.patch("os.close") as close, mock.patch("sys.stdout") as out:
            stat.return_value.st_mode = 0o100644
            self.assertEqual(main([".git"]), 1)
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)
            out.buffer.write.assert_called_once_with(b"error bad-char\n")

    def test_check_script_is_offline(self):
        path = ROOT / "check"
        self.assertTrue(os.access(path, os.X_OK))
        self.assertIn(b"python3 -B", path.read_bytes())
        self.assertNotIn(b"mktemp", path.read_bytes())

    def test_packaging_metadata(self):
        data = (ROOT / "pyproject.toml").read_bytes()
        self.assertEqual(len(data), 601)
        self.assertEqual(hashlib.md5(data).hexdigest(), "d492de4cf84d23703bc48c8f907e7bb2")
        for value in (b'kid-mod11-check', b'0.1.0', b'setuptools.build_meta', b'Check one saved Norwegian KID with modulus 11 offline.', b'requires-python = ">=3.9"', b'license = "MIT"', b'kid_mod11_check.cli:main', b'https://github.com/bde-labs/kid-mod11-check', b'https://github.com/bde-labs/kid-mod11-check/issues', b'setuptools>=77', b'packages = ["kid_mod11_check"]'):
            self.assertIn(value, data)

    def test_readme_bytes(self):
        data = (ROOT / "README.md").read_bytes()
        self.assertEqual(len(data), 2011)
        self.assertEqual(hashlib.md5(data).hexdigest(), "fe7387095ab451789245eead81e9f933")
