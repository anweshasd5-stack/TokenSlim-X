from agent.repository import rank_files, count_source_files


def build_context(workdir, task, test_output, max_files=3):
    """Select relevant source files and build compact context."""

    selected = rank_files(
        workdir=workdir,
        task=task,
        test_output=test_output,
        max_files=max_files
    )

    sections = []

    for item in selected:
        section = (
            f"FILE: {item['path']}\n"
            f"```\n"
            f"{item['source']}\n"
            f"```"
        )
        sections.append(section)

    context = "\n\n".join(sections)
    source_characters = sum(len(item["source"]) for item in selected)

    return {
        "context": context,
        "selected_files": [item["path"] for item in selected],
        "files_selected": len(selected),
        "files_available": count_source_files(workdir),
        "context_characters": len(context),
        "source_characters": source_characters
    }
