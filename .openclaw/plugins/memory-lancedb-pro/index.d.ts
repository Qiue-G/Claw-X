/**
 * Memory LanceDB Pro Plugin
 * Enhanced LanceDB-backed long-term memory with hybrid retrieval and multi-scope isolation
 */
import type { OpenClawPluginApi } from "openclaw/plugin-sdk";
interface PluginConfig {
    embedding: {
        provider: "openai-compatible";
        apiKey?: string;
        model?: string;
        baseURL?: string;
        dimensions?: number;
        taskQuery?: string;
        taskPassage?: string;
        normalized?: boolean;
        chunking?: boolean;
    };
    dbPath?: string;
    autoCapture?: boolean;
    autoRecall?: boolean;
    autoRecallMinLength?: number;
    autoRecallMinRepeated?: number;
    autoRecallTopK?: number;
    autoRecallSelectionMode?: AutoRecallSelectionMode;
    autoRecallCategories?: MemoryCategory[];
    autoRecallExcludeReflection?: boolean;
    autoRecallMaxAgeDays?: number;
    autoRecallMaxEntriesPerKey?: number;
    captureAssistant?: boolean;
    retrieval?: {
        mode?: "hybrid" | "vector";
        vectorWeight?: number;
        bm25Weight?: number;
        minScore?: number;
        rerank?: "cross-encoder" | "lightweight" | "none";
        candidatePoolSize?: number;
        rerankApiKey?: string;
        rerankModel?: string;
        rerankEndpoint?: string;
        rerankProvider?: "jina" | "siliconflow" | "voyage" | "pinecone" | "vllm";
        recencyHalfLifeDays?: number;
        recencyWeight?: number;
        filterNoise?: boolean;
        lengthNormAnchor?: number;
        hardMinScore?: number;
        timeDecayHalfLifeDays?: number;
        reinforcementFactor?: number;
        maxHalfLifeMultiplier?: number;
    };
    scopes?: {
        default?: string;
        definitions?: Record<string, {
            description: string;
        }>;
        agentAccess?: Record<string, string[]>;
    };
    enableManagementTools?: boolean;
    sessionStrategy?: SessionStrategy;
    sessionMemory?: {
        enabled?: boolean;
        messageCount?: number;
    };
    selfImprovement?: {
        enabled?: boolean;
        beforeResetNote?: boolean;
        skipSubagentBootstrap?: boolean;
        ensureLearningFiles?: boolean;
    };
    memoryReflection?: {
        enabled?: boolean;
        storeToLanceDB?: boolean;
        injectMode?: ReflectionInjectMode;
        agentId?: string;
        messageCount?: number;
        maxInputChars?: number;
        timeoutMs?: number;
        thinkLevel?: ReflectionThinkLevel;
        errorReminderMaxEntries?: number;
        dedupeErrorSignals?: boolean;
        recall?: {
            mode?: ReflectionRecallMode;
            topK?: number;
            includeKinds?: ReflectionRecallKind[];
            maxAgeDays?: number;
            maxEntriesPerKey?: number;
            minRepeated?: number;
            minScore?: number;
            minPromptLength?: number;
        };
    };
    mdMirror?: {
        enabled?: boolean;
        dir?: string;
    };
}
type ReflectionThinkLevel = "off" | "minimal" | "low" | "medium" | "high";
type SessionStrategy = "memoryReflection" | "systemSessionMemory" | "none";
type ReflectionInjectMode = "inheritance-only" | "inheritance+derived";
type ReflectionRecallMode = "fixed" | "dynamic";
type ReflectionRecallKind = "invariant" | "derived";
type AutoRecallSelectionMode = "mmr" | "setwise-v2";
type MemoryCategory = "preference" | "fact" | "decision" | "entity" | "other" | "reflection";
export declare function readSessionConversationWithResetFallback(sessionFilePath: string, messageCount: number): Promise<string | null>;
export declare function shouldCapture(text: string): boolean;
export declare function detectCategory(text: string): "preference" | "fact" | "decision" | "entity" | "other";
declare const memoryLanceDBProPlugin: {
    id: string;
    name: string;
    description: string;
    kind: "memory";
    register(api: OpenClawPluginApi): void;
};
export declare function parsePluginConfig(value: unknown): PluginConfig;
export default memoryLanceDBProPlugin;
//# sourceMappingURL=index.d.ts.map