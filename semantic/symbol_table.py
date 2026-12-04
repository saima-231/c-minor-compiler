from dataclasses import dataclass, field
from typing import Optional


class SymbolTableError(Exception):
    """Raised when a symbol-table operation is invalid."""
    pass


@dataclass
class Symbol:
    name: str
    kind: str
    type: str
    line: int
    column: int
    scope_id: int

    # Function-specific information
    parameters: tuple[str, ...] = ()
    defined: bool = False

    # Unique identity for variables and parameters.
    # This is important when generating Student IR.
    symbol_id: Optional[str] = None

    # Retain source AST nodes for semantic analysis.
    declaration_node: object = None
    definition_node: object = None


@dataclass
class Scope:
    scope_id: int
    name: str
    parent: Optional["Scope"] = None

    symbols: dict[str, Symbol] = field(default_factory=dict)
    children: list["Scope"] = field(default_factory=list)


class SymbolTable:
    """
    Manages symbols and nested lexical scopes.

    Supported symbol kinds:
        - variable
        - parameter
        - function

    Variable and parameter declarations are unique within
    their own scope. Inner scopes may shadow outer scopes.
    """

    def __init__(self):
        self._next_scope_id = 0
        self._next_variable_id = 0

        self.global_scope = self._create_scope(
            name="global",
            parent=None
        )

        self.current_scope = self.global_scope

    # -------------------------------------------------
    # Scope management
    # -------------------------------------------------

    def _create_scope(self, name, parent):
        scope = Scope(
            scope_id=self._next_scope_id,
            name=name,
            parent=parent
        )

        self._next_scope_id += 1

        if parent is not None:
            parent.children.append(scope)

        return scope

    def enter_scope(self, name="block"):
        """Create and enter a new nested scope."""
        new_scope = self._create_scope(
            name=name,
            parent=self.current_scope
        )

        self.current_scope = new_scope
        return new_scope

    def exit_scope(self):
        """Leave the current scope and return to its parent."""
        if self.current_scope.parent is None:
            raise SymbolTableError(
                "Cannot exit the global scope."
            )

        exited_scope = self.current_scope
        self.current_scope = exited_scope.parent

        return exited_scope

    # -------------------------------------------------
    # Symbol creation
    # -------------------------------------------------

    def _new_symbol(
        self,
        name,
        kind,
        type,
        line,
        column,
        parameters=(),
        defined=False,
        declaration_node=None,
        definition_node=None
    ):
        symbol_id = None

        if kind in ("variable", "parameter"):
            symbol_id = f"v{self._next_variable_id}"
            self._next_variable_id += 1

        elif kind == "function":
            symbol_id = f"f:{name}"

        else:
            raise SymbolTableError(
                f"Unknown symbol kind: {kind}"
            )

        return Symbol(
            name=name,
            kind=kind,
            type=type,
            line=line,
            column=column,
            scope_id=self.current_scope.scope_id,
            parameters=tuple(parameters),
            defined=defined,
            symbol_id=symbol_id,
            declaration_node=declaration_node,
            definition_node=definition_node
        )

    # -------------------------------------------------
    # Declaration
    # -------------------------------------------------

    def define(
        self,
        name,
        kind,
        type,
        line,
        column,
        parameters=(),
        defined=False,
        declaration_node=None,
        definition_node=None
    ):
        """
        Declare a symbol in the current scope.

        Raises SymbolTableError if the name already exists
        in the current scope.

        Shadowing symbols from parent scopes is allowed.
        """

        if not isinstance(name, str) or not name:
            raise SymbolTableError(
                "Symbol name cannot be empty."
            )

        if name in self.current_scope.symbols:
            previous = self.current_scope.symbols[name]

            raise SymbolTableError(
                f"Duplicate declaration of '{name}' "
                f"in scope {self.current_scope.scope_id}. "
                f"Previous declaration at "
                f"{previous.line}:{previous.column}."
            )

        symbol = self._new_symbol(
            name=name,
            kind=kind,
            type=type,
            line=line,
            column=column,
            parameters=parameters,
            defined=defined,
            declaration_node=declaration_node,
            definition_node=definition_node
        )

        self.current_scope.symbols[name] = symbol

        return symbol

    # -------------------------------------------------
    # Lookup
    # -------------------------------------------------

    def lookup_current(self, name):
        """Search only the current scope."""
        return self.current_scope.symbols.get(name)

    def lookup(self, name):
        """
        Search from the current scope outward.

        The nearest declaration is returned first.
        This supports nested scopes and shadowing.
        """

        scope = self.current_scope

        while scope is not None:
            symbol = scope.symbols.get(name)

            if symbol is not None:
                return symbol

            scope = scope.parent

        return None

    def lookup_global(self, name):
        """Search only the global scope."""
        return self.global_scope.symbols.get(name)

    # -------------------------------------------------
    # Inspection
    # -------------------------------------------------

    def get_all_symbols(self):
        """Return all symbols in deterministic scope order."""
        result = []

        def visit(scope):
            for name in sorted(scope.symbols):
                result.append(scope.symbols[name])

            for child in scope.children:
                visit(child)

        visit(self.global_scope)

        return result

    def get_scope_symbols(self, scope=None):
        """Return symbols declared directly in one scope."""
        if scope is None:
            scope = self.current_scope

        return [
            scope.symbols[name]
            for name in sorted(scope.symbols)
        ]

    def dump(self):
        """Return a deterministic, human-readable symbol table."""
        lines = []

        def visit(scope, depth=0):
            indent = "  " * depth

            lines.append(
                f"{indent}Scope {scope.scope_id}: {scope.name}"
            )

            for name in sorted(scope.symbols):
                symbol = scope.symbols[name]

                details = (
                    f"{indent}  {symbol.name} "
                    f"| kind={symbol.kind} "
                    f"| type={symbol.type} "
                    f"| id={symbol.symbol_id} "
                    f"| location={symbol.line}:{symbol.column}"
                )

                if symbol.kind == "function":
                    details += (
                        f" | parameters={symbol.parameters}"
                        f" | defined={symbol.defined}"
                    )

                lines.append(details)

            for child in scope.children:
                visit(child, depth + 1)

        visit(self.global_scope)

        return "\n".join(lines)
