# CLAUDE.md - AI Assistant Guide for zamealalka

## Project Overview

**zamealalka** is a video processing tool designed to automatically adjust video playback speed based on subtitle timing to achieve optimal readability. The primary goal is to ensure that subtitles display at a comfortable reading speed (target: 17 CPS - Characters Per Second).

### Project Purpose

The tool analyzes SRT subtitle files to find sections with high character-per-second rates and intelligently slows down video playback to maintain readability across all subtitle segments.

## Project Requirements

The core functionality includes:

1. **Find Maximum CPS**: Analyze SRT subtitle files to identify the highest CPS (characters per second) value
2. **Calculate Time Adjustment**: Determine the necessary time extension to bring maximum CPS down to target (17 CPS)
3. **Adjust Subtitle Timing**: Apply time adjustments proportionally across all subtitle entries
4. **Process Video**: Slow down the video file to match the adjusted subtitle duration

### Target Quality Metrics
- **Target CPS**: 17 characters per second (optimal reading speed)
- **Quality Level**: 5+ (high quality output)

## Repository Structure

```
zamealalka/
├── README.md           # Basic project information
├── CLAUDE.md          # This file - AI assistant guidelines
└── .git/              # Git repository data
```

### Planned Structure (as project develops)

```
zamealalka/
├── src/               # Source code
│   ├── srt_parser.py  # SRT file parsing and analysis
│   ├── cps_calculator.py  # CPS calculation logic
│   ├── video_processor.py # Video slowdown functionality
│   └── main.py        # Main application entry point
├── tests/             # Unit and integration tests
├── examples/          # Example SRT and video files
├── docs/              # Additional documentation
├── requirements.txt   # Python dependencies
├── README.md          # Project overview
└── CLAUDE.md         # This file
```

## Development Workflow

### Branch Strategy

- **Development Branch**: `claude/claude-md-mkb1fx3m2u3c6v4s-lMrz7`
- **Main Branch**: (to be determined)
- All development work should be committed to the feature branch
- Never push directly to main without explicit permission

### Commit Guidelines

1. **Clear, Descriptive Messages**: Use imperative mood (e.g., "Add SRT parser", "Fix CPS calculation")
2. **Logical Commits**: Group related changes together
3. **Test Before Commit**: Ensure code works before committing

### Git Operations

**Pushing:**
```bash
git push -u origin claude/claude-md-mkb1fx3m2u3c6v4s-lMrz7
```

**Fetching:**
```bash
git fetch origin claude/claude-md-mkb1fx3m2u3c6v4s-lMrz7
```

**Network Retry Policy:**
- Retry failed network operations up to 4 times
- Use exponential backoff: 2s, 4s, 8s, 16s

## Technical Specifications

### CPS (Characters Per Second) Calculation

```
CPS = Total Characters / Duration in Seconds
```

For each subtitle entry:
1. Count all characters (including spaces)
2. Calculate display duration: `end_time - start_time`
3. Compute CPS for that segment
4. Track maximum CPS across all segments

### Time Adjustment Formula

```
Required Slowdown Factor = Max CPS / Target CPS (17)
New Duration = Original Duration × Slowdown Factor
```

### Video Processing Requirements

- Maintain original video quality
- Preserve audio pitch during slowdown
- Ensure subtitle synchronization with adjusted video
- Support common video formats (MP4, MKV, AVI)

## Key Conventions for AI Assistants

### File Operations

1. **Always Read Before Edit**: Never modify files without reading them first
2. **Prefer Editing Over Creating**: Modify existing files rather than creating new ones
3. **No Unnecessary Files**: Avoid creating documentation or files unless explicitly needed

### Code Quality

1. **Security First**: Watch for command injection, path traversal, and input validation issues
2. **Simple Solutions**: Avoid over-engineering; implement only what's requested
3. **No Premature Optimization**: Don't add features or abstractions for hypothetical future needs
4. **Minimal Complexity**: Three similar lines are better than a premature abstraction

### Development Practices

1. **Test Critical Functionality**: CPS calculations, time adjustments, video processing
2. **Handle Edge Cases**: Empty subtitles, malformed SRT files, very short/long durations
3. **Error Messages**: Provide clear, actionable error messages in Russian and English
4. **Performance**: Consider processing time for large subtitle files and long videos

### Language Considerations

- User communicates in Russian
- Code comments and documentation should support both Russian and English
- Error messages should be clear in the user's language

## Dependencies and Tools

### Recommended Python Libraries

- **pysrt** or **srt**: SRT file parsing
- **ffmpeg-python** or **moviepy**: Video processing
- **argparse**: Command-line interface
- **pytest**: Testing framework

### System Requirements

- Python 3.7+
- FFmpeg (for video processing)
- Sufficient disk space for video processing

## Testing Strategy

### Unit Tests
- SRT parsing accuracy
- CPS calculation correctness
- Time adjustment algorithms
- Edge case handling

### Integration Tests
- End-to-end workflow with sample files
- Various video formats and codecs
- Different subtitle encoding types

### Test Data
- Sample SRT files with varying CPS rates
- Short test video clips
- Edge cases: very fast subtitles, overlapping times, special characters

## Common Operations

### Analyzing an SRT File
```python
# Read and parse SRT
# Calculate CPS for each subtitle
# Identify maximum CPS
# Report statistics
```

### Adjusting Subtitle Timing
```python
# Calculate slowdown factor
# Apply time adjustments to all entries
# Validate no overlapping subtitles
# Write adjusted SRT file
```

### Processing Video
```python
# Calculate new video duration
# Apply slowdown filter (preserve pitch)
# Maintain quality settings
# Export processed video
```

## Error Handling

### Common Issues

1. **Malformed SRT Files**: Validate format, provide clear error messages
2. **Missing Video Files**: Check file existence before processing
3. **Insufficient Disk Space**: Validate before starting video processing
4. **Unsupported Formats**: Clear message about supported formats
5. **Division by Zero**: Handle zero-duration subtitle entries

### Recovery Strategies

- Validate inputs before processing
- Create backups of original files
- Provide progress indicators for long operations
- Allow graceful cancellation

## Performance Considerations

1. **Large Files**: Stream SRT parsing for very large subtitle files
2. **Video Processing**: Use hardware acceleration when available (FFmpeg)
3. **Memory Usage**: Avoid loading entire video into memory
4. **Progress Reporting**: Show progress for operations taking >5 seconds

## Future Enhancements (Potential)

- GUI interface for non-technical users
- Batch processing multiple video/subtitle pairs
- Configurable target CPS (not just 17)
- Different slowdown strategies (non-linear, per-scene)
- Support for multiple subtitle tracks
- Preview functionality before full processing
- Cloud processing support

## Communication Guidelines

### With User
- Acknowledge instructions in Russian when provided
- Confirm understanding before major operations
- Report progress on long-running tasks
- Ask for clarification when requirements are ambiguous

### In Code
- Clear variable names (English preferred for code)
- Comments in English for international collaboration
- User-facing messages in Russian

## Current Status

**Repository State**: Minimal initialization
- Created: Initial commit only
- Files: README.md (minimal content)
- Next Steps: Implement core functionality per requirements

## Quick Reference

### Target CPS: 17 characters/second
### Quality Target: 5+
### Branch: claude/claude-md-mkb1fx3m2u3c6v4s-lMrz7

## Notes for AI Assistants

1. **This is a new project**: Expect to build from scratch
2. **User Requirements are Clear**: Follow the 4-step process outlined above
3. **Language Context**: User prefers Russian for communication
4. **Focus on Core Functionality**: Implement the requirements, avoid scope creep
5. **Quality Matters**: Target CPS of 17 is specific and important
6. **Test Thoroughly**: Video and subtitle processing must be accurate

## Resources

### SRT Format Reference
```
1
00:00:01,000 --> 00:00:04,000
First subtitle text

2
00:00:04,500 --> 00:00:08,000
Second subtitle text
```

### CPS Calculation Example
```
Text: "Hello, world!" (13 characters)
Duration: 00:00:01,000 to 00:00:03,000 (2 seconds)
CPS: 13 / 2 = 6.5
```

### Video Slowdown Example
```
Original Duration: 60 seconds
Max CPS Found: 34
Target CPS: 17
Slowdown Factor: 34 / 17 = 2.0
New Duration: 60 × 2.0 = 120 seconds
```

---

**Last Updated**: 2026-01-12
**Repository**: basharavepta-sudo/zamealalka
**Primary Language**: Python (planned)
**Status**: Initial Planning Phase
