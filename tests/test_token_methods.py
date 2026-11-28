# Most of the following tests are trivial but they are there in
# case we make a typo when changing code. It happens...


from token_utils import tokenize, untokenize, make_fake_token, add_operator


def test_contains():
    tokens = tokenize("name = 'Bob'")
    assert "name" in tokens[0]
    assert "Bob" in tokens[2]
    assert "'Bob'" in tokens[2]


def test_clone():
    tokens = tokenize("a")
    copy = tokens[0].clone()
    assert copy.is_identical(tokens[0])


def test_len():
    tokens = tokenize("name = 'Albert'")
    assert tokens[0] == "name"
    assert len(tokens[0]) == 4
    assert tokens[1] == "="
    assert len(tokens[1]) == 1
    assert tokens[2] == "'Albert'"
    assert len(tokens[2]) == 8


def test_is_assignment():
    for op_string in [
        "=",
        "+=",
        "-=",
        "*=",
        "@=",
        "/=",
        "//=",
        "%=",
        "**=",
        ">>=",
        "<<=",
        "&=",
        "^=",
        "|=",
        ":=",
    ]:
        token = make_fake_token(string=op_string)
        assert token.is_assignment()


def test_is_bitwise():
    for op_string in ["^", "&", "|", "<<", ">>", "~"]:
        token = make_fake_token(string=op_string)
        assert token.is_bitwise()


def test_is_comparison():
    for op_string in ["<", ">", "<=", ">=", "==", "!="]:
        token = make_fake_token(string=op_string)
        assert token.is_comparison()


def test_is_math_operator():
    for op_string in ["+", "-", "*", "**", "@", "/", "//", "%"]:
        token = make_fake_token(string=op_string)
        assert token.is_math_operator()


def test_is_other_operatar():
    token = make_fake_token(string=":")
    assert token.is_other_operator()


def test_is_open_bracket():
    tokens = tokenize("{([")
    for token in tokens:
        if token.is_space():
            continue
        assert token.is_open_bracket()


def test_is_close_bracket():
    tokens = tokenize("]})")
    for token in tokens:
        if token.is_space():
            continue
        assert token.is_close_bracket()


def test_is_bracket():
    tokens = tokenize("{}()[]")
    for token in tokens:
        if token.is_space():
            continue
        assert token.is_bracket()
    fake_token = make_fake_token(string="()")
    assert not fake_token.is_bracket()
    tokens = tokenize("a b c 1 2 3")
    for token in tokens:
        if token.is_space():
            continue
        assert len(token.string) == 1
        assert not token.is_bracket()


def test_is_comment():
    tokens = tokenize("a # comment")
    assert not tokens[0].is_comment()
    assert tokens[0] == "a"
    assert tokens[1].is_comment()
    assert tokens[1] == "# comment"


def test_is_complex():
    tokens = tokenize("1.0 + 2.0j - 1")
    assert tokens[0] == "1.0"
    assert not tokens[0].is_complex()
    assert tokens[2] == "2.0j"
    assert tokens[2].is_complex()
    assert tokens[4] == "1"
    assert not tokens[4].is_complex()


def test_is_f_string():
    tokens = tokenize("f'{something}' 'other'")
    assert tokens[0].is_string()
    assert tokens[0].is_f_string()
    assert tokens[1].is_string()
    assert not tokens[1].is_f_string()

    tokens = tokenize("rf'something'")
    assert tokens[0].is_f_string()
    tokens = tokenize("rF'something'")
    assert tokens[0].is_f_string()
    tokens = tokenize("Rf'something'")
    assert tokens[0].is_f_string()
    tokens = tokenize("RF'something'")
    assert tokens[0].is_f_string()


def test_is_float():
    tokens = tokenize("1.0 + 2.0j - 1")
    assert tokens[0] == "1.0"
    assert tokens[0].is_float()
    assert tokens[2] == "2.0j"
    assert not tokens[2].is_float()
    assert tokens[4] == "1"
    assert not tokens[4].is_float()


def test_is_identical():
    tok1 = make_fake_token()
    tok2 = make_fake_token()
    tok3 = make_fake_token(string="|")

    assert tok1.is_identical(tok2)
    assert not tok1.is_identical(tok3)


def test_is_identifier():
    tokens = tokenize("def test")
    assert tokens[0] == "def"
    assert not tokens[0].is_identifier()
    assert tokens[1] == "test"
    assert tokens[1].is_identifier()


def test_immediately_before_and_after():
    tokens = tokenize("**/ =")
    assert tokens[0] == "**"
    assert tokens[1] == "/"
    assert tokens[2] == "="
    assert tokens[0].is_immediately_before(tokens[1])
    assert tokens[1].is_immediately_after(tokens[0])
    assert not tokens[1].is_immediately_before(tokens[2])
    assert not tokens[2].is_immediately_after(tokens[1])


def test_is_in():
    tokens = tokenize("2+4-5")
    for token in tokens:
        if not token.string.strip():
            continue
        assert token.is_in(["2", "+", "4", "-", "5"])
        assert not token.is_in(["1", "3", "*", "/"])


def test_is_integer():
    tokens = tokenize("1.0 + 2.0j - 1")
    assert tokens[0] == "1.0"
    assert not tokens[0].is_integer()
    assert tokens[2] == "2.0j"
    assert not tokens[2].is_integer()
    assert tokens[4] == "1"
    assert tokens[4].is_integer()


def test_is_keyword():
    tokens = tokenize("def test")
    assert tokens[0] == "def"
    assert tokens[0].is_keyword()
    assert tokens[1] == "test"
    assert not tokens[1].is_keyword()


def test_is_matching_bracket():
    tokens = [make_fake_token(string=br) for br in ["(", ")", "[", "]", "{", "}"]]
    for i in range(0, 5, 2):
        assert tokens[i].is_matching_bracket(tokens[i + 1])
        assert tokens[i + 1].is_matching_bracket(tokens[i])
        assert not tokens[i].is_matching_bracket(tokens[i])


def test_is_name():
    tokens = tokenize("def test")
    assert tokens[0] == "def"
    assert tokens[0].is_name()
    assert tokens[1] == "test"
    assert tokens[1].is_name()


def test_is_number():
    tokens = tokenize("1.0 + 2.0j - 1 + 0o123 + 0x1A")
    assert tokens[0] == "1.0"
    assert tokens[0].is_number()
    assert tokens[2] == "2.0j"
    assert tokens[2].is_number()
    assert tokens[4] == "1"
    assert tokens[4].is_number()
    assert tokens[6] == "0o123"
    assert tokens[6].is_number()
    assert tokens[8] == "0x1A"
    assert tokens[8].is_number()


def test_is_operator():
    tokens = tokenize("a = - 3")
    assert tokens[1] == "="
    assert tokens[1].is_operator()
    assert tokens[2] == "-"
    assert tokens[2].is_operator()
    assert not tokens[0].is_operator()


def test_is_string():
    tokens = tokenize("name = 'Bob'")
    assert not tokens[0].is_string()
    assert tokens[2].is_string()


def test_is_unclosed_string():
    tokens = tokenize("' a")
    assert tokens[0].is_unclosed_string()

    tokens = tokenize("'''   ")
    assert tokens[0].is_unclosed_string()


def test_make_fake():
    from token_utils import make_fake_token

    fake = make_fake_token()
    source = "a = b"
    tokens = tokenize(source)
    tokens.insert(0, fake)
    assert untokenize(tokens) == "$a = b"


def test_add_operator():
    assert add_operator("=", "equal") is False
    assert add_operator("!!!!!", "surprise", category="other") is True
    tokens = tokenize("!!!!!")
    new_tokens = [tok for tok in tokens if tok.is_operator()]
    assert len(new_tokens) == 1
    surprise = new_tokens[0]
    assert surprise == "!!!!!"
    assert surprise.is_other_operator()
