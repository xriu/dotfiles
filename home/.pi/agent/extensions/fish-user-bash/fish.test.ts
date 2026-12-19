import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
	chmodSync,
	existsSync,
	mkdirSync,
	mkdtempSync,
	rmSync,
	symlinkSync,
	writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";
import type { BashOperations, ExtensionContext, UserBashEvent } from "@earendil-works/pi-coding-agent";
import { createFishUserBashHandler, resolveFishShell } from "./fish.ts";

const tempRoot = mkdtempSync(join(tmpdir(), "fish-user-bash-"));
after(() => rmSync(tempRoot, { recursive: true, force: true }));

// Locate a real fish executable without resolveFishShell, so the tests below do
// not check the function against itself.
function findFish(): string | undefined {
	const which = spawnSync("which", ["fish"], { encoding: "utf8" });
	const found = which.status === 0 ? which.stdout.trim() : "";
	if (found && existsSync(found)) {
		return found;
	}
	for (const candidate of ["/opt/homebrew/bin/fish", "/usr/local/bin/fish", "/usr/bin/fish"]) {
		if (existsSync(candidate)) {
			return candidate;
		}
	}
	return undefined;
}

const fishPath = findFish();
const noFish = fishPath === undefined ? "no fish executable on this machine" : false;

type ExecCall = { command: string; cwd: string; options: unknown };

function recordingOperations(calls: ExecCall[]): BashOperations {
	return {
		async exec(command, cwd, options) {
			calls.push({ command, cwd, options });
			return { exitCode: 0 };
		},
	};
}

function context(mode: string): ExtensionContext {
	return { mode } as unknown as ExtensionContext;
}

function tuiEvent(command: string, excludeFromContext = false): UserBashEvent {
	return { type: "user_bash", command, excludeFromContext, cwd: "/tmp" };
}

test("resolveFishShell rejects an unset, empty or relative SHELL", () => {
	assert.equal(resolveFishShell(undefined), undefined);
	assert.equal(resolveFishShell(""), undefined);
	assert.equal(resolveFishShell("fish"), undefined);
	assert.equal(resolveFishShell("./fish"), undefined);
});

test("resolveFishShell rejects a shell that is not fish", () => {
	assert.equal(resolveFishShell("/bin/bash"), undefined);
});

test("resolveFishShell rejects a missing path", () => {
	assert.equal(resolveFishShell(join(tempRoot, "missing", "fish")), undefined);
});

test("resolveFishShell rejects a directory named fish", () => {
	const dir = join(tempRoot, "directory", "fish");
	mkdirSync(dir, { recursive: true });
	assert.equal(resolveFishShell(dir), undefined);
});

test("resolveFishShell rejects a file named fish that is not executable", () => {
	const dir = join(tempRoot, "not-executable");
	mkdirSync(dir, { recursive: true });
	const file = join(dir, "fish");
	writeFileSync(file, "#!/bin/sh\n");
	chmodSync(file, 0o644);
	assert.equal(resolveFishShell(file), undefined);
});

test("resolveFishShell accepts a real fish executable", { skip: noFish }, () => {
	assert.ok(fishPath);
	assert.equal(resolveFishShell(fishPath), fishPath);
});

test("resolveFishShell accepts a symlink to fish", { skip: noFish }, () => {
	assert.ok(fishPath);
	const dir = join(tempRoot, "symlink");
	mkdirSync(dir, { recursive: true });
	const link = join(dir, "fish");
	symlinkSync(fishPath, link);
	assert.equal(resolveFishShell(link), link);
});

test("handler returns undefined outside TUI mode", { skip: noFish }, () => {
	const created: string[] = [];
	const handler = createFishUserBashHandler((shellPath) => {
		created.push(shellPath);
		return recordingOperations([]);
	}, () => fishPath);
	for (const mode of ["rpc", "print", "json"]) {
		assert.equal(handler(tuiEvent("echo hi"), context(mode)), undefined, mode);
	}
	assert.deepEqual(created, []);
});

test("handler returns undefined in TUI mode without a usable fish SHELL", () => {
	const created: string[] = [];
	const handler = (shell: string | undefined) =>
		createFishUserBashHandler((shellPath) => {
			created.push(shellPath);
			return recordingOperations([]);
		}, () => shell);
	const event = tuiEvent("echo hi");
	for (const shell of [undefined, "", "/bin/bash", join(tempRoot, "missing", "fish")]) {
		assert.equal(handler(shell)(event, context("tui")), undefined, String(shell));
	}
	assert.deepEqual(created, []);
});

test("handler runs ! and !! commands with fish operations in TUI mode", { skip: noFish }, async () => {
	for (const excludeFromContext of [false, true]) {
		const created: string[] = [];
		const calls: ExecCall[] = [];
		const handler = createFishUserBashHandler((shellPath) => {
			created.push(shellPath);
			return recordingOperations(calls);
		}, () => fishPath);
		const event = tuiEvent("ls | sort", excludeFromContext);
		const operations = handler(event, context("tui"))?.operations;
		assert.ok(operations, "expected fish operations");
		assert.deepEqual(created, [fishPath]);
		const options = { onData: () => {} };
		// Pi prepends shellCommandPrefix to the command it passes to exec. The
		// handler must ignore that argument and run the event command.
		const outcome = await operations.exec(
			`command -v mise >/dev/null && eval "$(mise hook-env -s bash)"\n${event.command}`,
			"/work",
			options,
		);
		assert.equal(outcome.exitCode, 0);
		assert.deepEqual(calls, [{ command: "ls | sort", cwd: "/work", options }]);
	}
});

test("handler reads SHELL from the environment by default", { skip: noFish }, () => {
	const previous = process.env.SHELL;
	process.env.SHELL = fishPath;
	try {
		const created: string[] = [];
		const handler = createFishUserBashHandler((shellPath) => {
			created.push(shellPath);
			return recordingOperations([]);
		});
		assert.ok(handler(tuiEvent("echo hi"), context("tui"))?.operations);
		assert.deepEqual(created, [fishPath]);
	} finally {
		if (previous === undefined) {
			delete process.env.SHELL;
		} else {
			process.env.SHELL = previous;
		}
	}
});
