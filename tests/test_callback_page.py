from portal_client.callback_page import render_callback_page


class TestCallbackPage:
    def test_success_page_sends_user_back_to_terminal(self):
        page = render_callback_page()

        assert page.startswith("<!DOCTYPE html>")
        assert "You’re signed in" in page
        assert "Return to your terminal" in page
        assert 'class="is-success"' in page
        assert "Sign-in failed" not in page

    def test_page_is_self_contained(self):
        page = render_callback_page()

        # The callback server is gone after this response, so nothing may be loaded
        # from localhost: logo and favicon are inlined.
        assert 'aria-label="Innoactive"' in page
        assert 'href="data:image/svg+xml,' in page
        assert 'src="/' not in page
        assert 'href="/' not in page

    def test_error_page_shows_code_and_description(self):
        page = render_callback_page("access_denied", "The user denied access.")

        assert "Sign-in failed" in page
        assert 'class="is-error"' in page
        assert "<code>access_denied</code>" in page
        assert "The user denied access." in page
        assert "innoactive-portal auth login" in page

    def test_error_page_without_description(self):
        page = render_callback_page("server_error")

        assert "<code>server_error</code>" in page
        assert "Portal did not say why." in page

    def test_error_values_are_escaped(self):
        page = render_callback_page("<b>bad</b>", '<script>alert("x")</script>')

        assert "<script>alert" not in page
        assert "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;" in page
        assert "&lt;b&gt;bad&lt;/b&gt;" in page
