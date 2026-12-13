"""Normalize APIM rawxml C# attributes for structural XML inspection only.
APIM emits raw C# quotes inside quoted XML attributes; ordinary XML parsers
cannot read that representation. This scanner preserves expression contents.
"""
import re,html
START=re.compile(r'\b(?:value|condition|key|code|reason)\s*=\s*([\"\'])(@[({])')
def normalize_apim_xml(source):
    result=[];cursor=0
    while True:
        match=START.search(source,cursor)
        if not match:result.append(source[cursor:]);break
        start=match.start(2);pos=start+1;stack=[];mode=None
        while pos<len(source):
            char=source[pos]
            if mode:
                if mode=='verbatim':
                    if char=='"':
                        if pos+1<len(source) and source[pos+1]=='"':pos+=2;continue
                        mode=None
                else:
                    if char=='\\':pos+=2;continue
                    if char==mode:mode=None
            else:
                if char=='"':mode='verbatim' if pos>0 and source[pos-1]=='@' else '"'
                elif char=="'":mode="'"
                elif char in '({[':stack.append(char)
                elif char in ')}]':
                    if not stack or '({['[')}]'.index(char)]!=stack.pop():raise ValueError('Unbalanced APIM expression')
                    if not stack:break
            pos+=1
        if pos>=len(source) or source[pos+1:pos+2]!=match[1]:raise ValueError('Unterminated APIM expression attribute')
        expression=source[start:pos+1]
        result.append(source[cursor:match.start(1)])
        result.append('"'+html.escape(html.unescape(expression),quote=True)+'"')
        cursor=pos+2
    return ''.join(result)
