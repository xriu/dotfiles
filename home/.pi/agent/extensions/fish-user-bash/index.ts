import { createLocalBashOperations, type ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { createFishUserBashHandler } from "./fish.ts";

/** Run Pi TUI `!` and `!!` commands in Fish when SHELL points to a usable Fish. */
export default function (pi: ExtensionAPI) {
	pi.on(
		"user_bash",
		createFishUserBashHandler((shellPath) => createLocalBashOperations({ shellPath })),
	);
}
