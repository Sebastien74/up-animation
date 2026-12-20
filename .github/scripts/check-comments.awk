# Flags any run of more than two consecutive prose comment lines.
# Structural and annotation lines are skipped; a PHP attribute is not a comment.
FNR==1 { c = 0 }
{
    line = $0
    is_comment = 0
    if (line ~ /^[[:space:]]*\/\//)              is_comment = 1
    else if (line ~ /^[[:space:]]*\/\*/)         is_comment = 1
    else if (line ~ /^[[:space:]]*\*/)           is_comment = 1
    else if (line ~ /^[[:space:]]*\{#/)          is_comment = 1
    else if (line ~ /^[[:space:]]*#[^[]/)        is_comment = 1
    else if (line ~ /^[[:space:]]*#[[:space:]]*$/) is_comment = 1

    if (!is_comment) { c = 0; next }
    if (line ~ /@/) next
    if (line ~ /(\*\/|#\})[[:space:]]*$/) { c = 0; next }
    if (line ~ /^[[:space:]]*\*[[:space:]]*$/) { c = 0; next }
    if (line ~ /^[[:space:]]*(\/\*\*?|\/\/|#|\{#)[[:space:]]*$/) next

    c++
    if (c == 3) print FILENAME ":" FNR
}
