/**
 * Run Pi TUI `!` and `!!` commands in Fish when SHELL points to a usable Fish.
 *
 * Pi sends the `user_bash` event before it runs the command. A handler that
 * returns `operations` replaces the shell backend. This module imports Pi types
 * only, so its tests run in Node without the Pi runtime package.
 */
import { accessSync, constants, statSync } from "node:fs";
import { basename, isAbsolute } from "node:path";
import type {
	BashOperations,
	ExtensionContext,
	UserBashEvent,
	UserBashEventResult,
} from "@earendil-works/pi-coding-agent";

/**
 * Return `shell` when it is an absolute path to an executable file named
 * `fish`. Return undefined for each other value.
 */
export function resolveFishShell(shell: string | undefined): string | undefined {
	if (!shell || !isAbsolute(shell) || basename(shell) !== "fish") {
		return undefined;
	}
	try {
		if (!statSync(shell).isFile()) {
			return undefined;
		}
		accessSync(shell, constants.X_OK);
	} catch {
		return undefined;
	}
	return shell;
}

/**
 * Build a `user_bash` handler for the TUI. Other modes, and a SHELL that is not
 * Fish, return undefined and keep the default bash backend.
 */
export function createFishUserBashHandler(
	createOperations: (shellPath: string) => BashOperations,
	getShell: () => string | undefined = () => process.env.SHELL,
): (event: UserBashEvent, ctx: ExtensionContext) => UserBashEventResult | undefined {
	return (event, ctx) => {
		// RPC mode has a UI, so test the mode and not ctx.hasUI.
		if (ctx.mode !== "tui") {
			return undefined;
		}
		const shell = resolveFishShell(getShell());
		if (!shell) {
			return undefined;
		}
		const fish = createOperations(shell);
		return {
			operations: {
				// Pi prepends shellCommandPrefix to the command of this call. The
				// prefix is bash syntax, so run the command from the event.
				exec: (_command, cwd, options) => fish.exec(event.command, cwd, options),
			},
		};
	};
}
