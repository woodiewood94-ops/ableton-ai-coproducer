# A/B preview and Co-Producer History

## Producer workflow

A/B is one temporary listening control beside Session Undo. The Producer controls Ableton's play, pause, and playhead throughout.

- **B** is selected after a committed edit and represents the current project settings.
- **A** temporarily restores the exact previous settings of that edit on the affected Ableton target. For a channel-wide EQ cut, the setting applies wherever that channel plays.
- Selecting **B** again reapplies the exact current settings. Both sides use the existing project signal path and the Producer's current playback position.

Each newly committed project edit replaces the active A/B pair and starts on B. This applies to manual Ableton edits and changes committed by the Co-Producer. A/B writes do not count as new committed edits and must not replace their own pair.

## History boundary

Co-Producer History records only edits committed through the Co-Producer. Manual Ableton edits refresh the A/B pair without adding a Co-Producer History entry. Temporary A/B toggles create no entries. Session Undo and Redo explicitly restore or reapply a committed change.

## Implementation status

The offline rehearsal demonstrates the controls with synthetic fixtures. The live implementation still needs to observe manual edits, capture a verified before/after pair, and temporarily restore and reapply the affected settings without moving the transport or touching unrelated settings.
