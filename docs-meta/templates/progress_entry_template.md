### {date} {time}
**Action:** {action}
{{#if details}}
**Details:** {details}
{{/if}}
{{#if files_changed}}
**Files Changed:**
{{#each files_changed}}
- {item}
{{/each}}
{{/if}}
{{#if outcome}}
**Outcome:** {outcome}
{{/if}}
{{#if next_steps}}
**Next Steps:** {next_steps}
{{/if}}
