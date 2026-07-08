from functions.python_filter import flag_dangerous_commands

def test_filter():
    test_cases = [
        {
            "name": "Safe Code",
            "code": "print('Hello World')\nx = 1 + 2\n",
            "should_flag": False
        },
        {
            "name": "OS System",
            "code": "import os\nos.system('ls')",
            "should_flag": True,
            "expected_substrings": ["Dangerous module import: os", "Dangerous os command: system"]
        },
        {
            "name": "OS Alias",
            "code": "import os as dangerous_os\ndangerous_os.system('ls')",
            "should_flag": True,
            "expected_substrings": ["Dangerous module import: os", "Dangerous os command: system"]
        },
        {
            "name": "From OS Import",
            "code": "from os import system\nsystem('ls')",
            "should_flag": True,
            "expected_substrings": ["Dangerous module import: os", "Dangerous os command: system"]
        },
        {
            "name": "From OS Import Alias",
            "code": "from os import system as s\ns('ls')",
            "should_flag": True,
            "expected_substrings": ["Dangerous module import: os", "Dangerous os command: system"]
        },
        {
            "name": "Subprocess Run",
            "code": "import subprocess\nsubprocess.run(['echo', 'hi'])",
            "should_flag": True,
            "expected_substrings": ["Dangerous module import: subprocess", "Dangerous subprocess command: run"]
        },
        {
            "name": "Eval",
            "code": "eval('2 + 2')",
            "should_flag": True,
            "expected_substrings": ["Dangerous built-in call: eval"]
        },
        {
            "name": "Dunder Access",
            "code": "x = ().__class__.__base__.__subclasses__()",
            "should_flag": True,
            "expected_substrings": ["Suspicious dunder attribute access: __class__", "Suspicious dunder attribute access: __subclasses__"]
        },
        {
            "name": "Open",
            "code": "with open('file.txt', 'w') as f:\n    f.write('hi')",
            "should_flag": True,
            "expected_substrings": ["Dangerous built-in call: open"]
        },
        {
            "name": "Syntax Error",
            "code": "if True print('hi')",
            "should_flag": True,
            "expected_substrings": ["Syntax Error"]
        }
    ]

    all_passed = True
    for case in test_cases:
        flags = flag_dangerous_commands(case["code"])
        is_flagged = len(flags) > 0
        
        passed = True
        if is_flagged != case["should_flag"]:
            passed = False
        elif case["should_flag"]:
            for expected in case.get("expected_substrings", []):
                if not any(expected in f for f in flags):
                    passed = False
                    break
        
        if passed:
            print(f"PASS: {case['name']}")
        else:
            print(f"FAIL: {case['name']}")
            print(f"  Code: {case['code']}")
            print(f"  Flags: {flags}")
            all_passed = False
            
    if all_passed:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed.")

if __name__ == "__main__":
    test_filter()
