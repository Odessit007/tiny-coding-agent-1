import ast

DANGEROUS_MODULES = {
    'os', 'subprocess', 'shutil', 'importlib', 'socket', 'pickle', 'marshal', 'ctypes', 'winreg'
}

DANGEROUS_BUILTINS = {
    'eval', 'exec', 'compile', 'getattr', 'setattr', 'delattr', '__import__', 'open'
}

DANGEROUS_OS_ATTRIBUTES = {
    'system', 'popen', 'remove', 'unlink', 'rmdir', 'removedirs', 'rename', 'renames', 'replace', 'chmod', 'chown'
}

DANGEROUS_SUBPROCESS_ATTRIBUTES = {
    'run', 'Popen', 'call', 'check_call', 'check_output', 'getstatusoutput', 'getoutput'
}

DANGEROUS_SHUTIL_ATTRIBUTES = {
    'rmtree', 'move', 'copy', 'copy2', 'copyfile', 'copytree'
}


class DangerousCommandVisitor(ast.NodeVisitor):
    def __init__(self):
        self.flags = []
        self.aliases = {}  # Maps alias -> real module name or qualified name

    def visit_Import(self, node):
        for alias in node.names:
            real_name = alias.name
            alias_name = alias.asname or real_name
            if real_name in DANGEROUS_MODULES:
                self.flags.append(f"Dangerous module import: {real_name} (line {node.lineno})")
                self.aliases[alias_name] = real_name
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        module_name = node.module
        if module_name in DANGEROUS_MODULES:
            self.flags.append(f"Dangerous module import: {module_name} (line {node.lineno})")
            for alias in node.names:
                real_name = alias.name
                alias_name = alias.asname or real_name
                self.aliases[alias_name] = f"{module_name}.{real_name}"
        self.generic_visit(node)

    def visit_Call(self, node):
        # Check for built-ins or imported functions
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
            resolved_name = self.aliases.get(func_name, func_name)

            if resolved_name in DANGEROUS_BUILTINS:
                self.flags.append(f"Dangerous built-in call: {resolved_name} (line {node.lineno})")
            elif resolved_name.startswith('os.') and resolved_name.split('.')[1] in DANGEROUS_OS_ATTRIBUTES:
                self.flags.append(f"Dangerous os command: {resolved_name.split('.')[1]} (line {node.lineno})")
            elif resolved_name.startswith('subprocess.') and resolved_name.split('.')[1] in DANGEROUS_SUBPROCESS_ATTRIBUTES:
                self.flags.append(f"Dangerous subprocess command: {resolved_name.split('.')[1]} (line {node.lineno})")
            elif resolved_name.startswith('shutil.') and resolved_name.split('.')[1] in DANGEROUS_SHUTIL_ATTRIBUTES:
                self.flags.append(f"Dangerous shutil command: {resolved_name.split('.')[1]} (line {node.lineno})")

        # Check for module methods (e.g., os.system)
        elif isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                module_alias = node.func.value.id
                module_name = self.aliases.get(module_alias, module_alias)
                attr_name = node.func.attr

                if module_name == 'os' and attr_name in DANGEROUS_OS_ATTRIBUTES:
                    self.flags.append(f"Dangerous os command: {attr_name} (line {node.lineno})")
                elif module_name == 'subprocess' and attr_name in DANGEROUS_SUBPROCESS_ATTRIBUTES:
                    self.flags.append(f"Dangerous subprocess command: {attr_name} (line {node.lineno})")
                elif module_name == 'shutil' and attr_name in DANGEROUS_SHUTIL_ATTRIBUTES:
                    self.flags.append(f"Dangerous shutil command: {attr_name} (line {node.lineno})")

        self.generic_visit(node)

    def visit_Attribute(self, node):
        # Check for dunder attributes that are often used in sandbox escapes
        if node.attr.startswith('__') and node.attr.endswith('__'):
            if node.attr not in ('__name__', '__main__', '__init__', '__file__', '__builtins__'):
                self.flags.append(f"Suspicious dunder attribute access: {node.attr} (line {node.lineno})")
        self.generic_visit(node)


def flag_dangerous_commands(code_string: str) -> list:
    """
    Analyzes a Python code string and returns a list of flags for dangerous or destructive commands.
    """
    try:
        tree = ast.parse(code_string)
        visitor = DangerousCommandVisitor()
        visitor.visit(tree)
        return list(set(visitor.flags))  # Deduplicate and return
    except SyntaxError as e:
        return [f"Syntax Error in provided code: {e}"]
    except Exception as e:
        return [f"Error during analysis: {e}"]
