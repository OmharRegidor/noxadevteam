---
name: typescript-best-practices
description: TypeScript strictness rules to enforce. Use when planning a TypeScript feature or before writing/modifying any .ts/.tsx file.
---

# TypeScript Best Practices

## When to invoke
- Planning a TypeScript feature (Bryl, /noxa-build Phase 1)
- Before writing or modifying any .ts/.tsx file (Jazelei, Omhar, Phase 2)
- During code review (any reviewer, Phase 3)

## No escape hatches
- **No `any`.** Use `unknown` and narrow.
- **No `as any`.** No `as unknown as X`. If you genuinely cannot type something, document why in a one-line comment.
- **No non-null assertion `!`.** Narrow with `if (x === null) throw …` or `x ?? defaultValue`.
- **No `// @ts-ignore` / `// @ts-expect-error` without a one-line justification comment** linking to the underlying issue.

## Type narrowing
- **Discriminated unions over optional-field soup.**
  ```ts
  // Bad
  type Result = { ok?: boolean; data?: T; error?: Error };

  // Good
  type Result<T> = { ok: true; data: T } | { ok: false; error: Error };
  ```
- **Exhaustive switches with `never` check.**
  ```ts
  function assertNever(x: never): never { throw new Error(`Unhandled: ${x}`); }
  switch (kind) {
    case "a": return doA();
    case "b": return doB();
    default:  return assertNever(kind);
  }
  ```

## Inference over annotation
- **`satisfies` over annotation** when you want inference *and* a constraint.
  ```ts
  const config = { port: 3000, host: "localhost" } satisfies ServerConfig;
  // config.port is `number` (inferred), still checked against ServerConfig
  ```
- **No redundant annotations.** `const x: string = "y"` — drop the annotation.

## Branded types for IDs
- IDs of different entities are different types, not all `string`:
  ```ts
  type UserId = string & { readonly __brand: "UserId" };
  type PostId = string & { readonly __brand: "PostId" };
  ```
- A function that takes `UserId` must reject `PostId` at compile time.

## No enums
- **Use literal unions or `as const` objects.** Enums have runtime cost and odd type behavior.
  ```ts
  // Bad
  enum Status { Active, Inactive }

  // Good
  const Status = { Active: "active", Inactive: "inactive" } as const;
  type Status = (typeof Status)[keyof typeof Status];
  ```

## React types
- **`ReactNode`** for anything renderable (string, number, JSX, array, null).
- **`ReactElement`** for *only* a JSX element (rare; usually `ReactNode` is right).
- **`JSX.Element`** is what JSX expressions evaluate to; use as return type of components.
- **Props type after `React.FC` debate is settled:** prefer explicit `function Foo(props: Props): JSX.Element` over `React.FC<Props>` — clearer, no implicit `children`.

## Strict mode
- `tsconfig.json` MUST have:
  ```json
  { "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "exactOptionalPropertyTypes": true
  } }
  ```

## Anti-patterns to reject
- `Function` or `Object` as a type — use a specific signature or `Record<string, unknown>`.
- `any[]` as parameter — use `unknown[]` and narrow.
- `as` for "I know better than the compiler" without a one-line comment.
- Optional fields used where a discriminated union would model the state better.
- `enum` in new code.
