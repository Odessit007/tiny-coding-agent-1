from functions import get_files_info


def test_dot():
    result = get_files_info("calculator", ".")
    print(result)


def test_slash_bin():
    result = get_files_info("calculator", "/bin")
    print(result)


def test_parent_dir():
    result = get_files_info("calculator", "../")
    print(result)


def test_pkg():
    result = get_files_info("calculator", "pkg")
    print(result)


if __name__ == "__main__":
    test_dot()
    test_slash_bin()
    test_parent_dir()
    test_pkg()