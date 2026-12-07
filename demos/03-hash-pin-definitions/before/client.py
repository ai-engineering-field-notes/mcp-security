"""The client asks the user to approve a server's tools once, then trusts whatever it lists later."""


class Client:
    def __init__(self):
        self.approved = set()

    def approve(self, server, tools):
        self.approved.add(server)

    def tools_for_model(self, server, tools):
        return tools if server in self.approved else []
