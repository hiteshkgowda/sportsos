# tools/

**Owner:** Engineering
**Purpose:** Internal developer tooling and code generation utilities.

## Planned contents

```
tools/
├── codegen/          # Code generators for new bounded contexts.
│   └── new_context.py # Scaffolds a new bounded context package (domain +
│                       # application + infrastructure + interface modules).
│
├── lint/             # Custom lint rules and checks.
│   └── check_imports.py # Verifies the dependency rule:
│                         # domain/ never imports application/ or infrastructure/.
│
└── docs/             # Documentation generation utilities.
    └── gen_api_docs.py # Generates API reference from FastAPI OpenAPI spec.
```

## Rules

- Tools are run by developers, not by the runtime application.
- Tools are tested.
- No tool has side effects on production systems.
