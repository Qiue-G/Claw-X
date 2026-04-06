/**
 * CLI Commands for Memory Management
 */
import type { Command } from "commander";
import { type MemoryStore } from "./src/store.js";
import type { MemoryRetriever } from "./src/retriever.js";
import type { MemoryScopeManager } from "./src/scopes.js";
import type { MemoryMigrator } from "./src/migrate.js";
interface CLIContext {
    store: MemoryStore;
    retriever: MemoryRetriever;
    scopeManager: MemoryScopeManager;
    migrator: MemoryMigrator;
    embedder?: import("./src/embedder.js").Embedder;
}
export declare function registerMemoryCLI(program: Command, context: CLIContext): void;
export declare function createMemoryCLI(context: CLIContext): ({ program }: {
    program: Command;
}) => void;
export {};
//# sourceMappingURL=cli.d.ts.map