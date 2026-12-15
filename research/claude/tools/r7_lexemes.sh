#!/bin/sh
# Round 7: the operator and punctuation tables of five languages, read from their own
# toolchains (Rust's from its reference, which has no runtime table). Prints
# "lexeme<TAB>languages" sorted, to research/claude/data/round-7/lexemes.tsv.
set -e
W=$(mktemp -d)
python3 -c "import token; print('\n'.join('py '+t for t in token.EXACT_TOKEN_TYPES))" > "$W/all"
cat > "$W/g.go" <<'G'
package main
import ("fmt";"go/token")
func main(){ for t:=token.Token(0); t<token.Token(100); t++ { if t.IsOperator() { fmt.Println("go "+t.String()) } } }
G
(cd "$W" && go run g.go) >> "$W/all"
cat > "$W/t.cjs" <<'T'
const ts=require(process.argv[2]);
for(let k=ts.SyntaxKind.FirstPunctuation;k<=ts.SyntaxKind.LastPunctuation;k++) console.log('js '+ts.tokenToString(k));
T
node "$W/t.cjs" "$(npm root -g)/typescript" >> "$W/all"
cat > "$W/J.java" <<'J'
import com.sun.tools.javac.parser.Tokens.TokenKind;
public class J{public static void main(String[] a){for(TokenKind k:TokenKind.values()){if(k.name!=null&&!Character.isLetter(k.name.charAt(0))&&!k.name.equals("_"))System.out.println("java "+k.name);}}}
J
(cd "$W" && javac --add-exports jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED J.java 2>/dev/null && java --add-exports jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED J 2>/dev/null) >> "$W/all"
# Rust: https://doc.rust-lang.org/reference/tokens.html, table "Punctuation" (fetched 2026-12-15).
for t in '...' '..=' '<<=' '>>=' '!=' '%=' '&&' '&=' '*=' '+=' '-=' '->' '..' '/=' '::' '<-' '<<' '<=' '==' '=>' '>=' '>>' '^=' '|=' '||' '!' '#' '$' '%' '&' '(' ')' '*' '+' ',' '-' '.' '/' ':' ';' '<' '=' '>' '?' '@' '[' ']' '^' '{' '|' '}' '~'; do
  echo "rs $t" >> "$W/all"
done
python3 - "$W/all" <<'P'
import sys, collections
langs = collections.defaultdict(set)
for line in open(sys.argv[1]):
    lang, lex = line.rstrip("\n").split(" ", 1)
    langs[lex].add(lang)
order = ["py", "rs", "js", "go", "java"]
for lex in sorted(langs):
    print(f"{lex}\t{','.join(l for l in order if l in langs[lex])}")
P
rm -rf "$W"
