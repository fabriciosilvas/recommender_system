from incoming_data.user import User
from incoming_data.collaboration import Collaboration


class Users:
    def __init__(
        self,
        trustor: User,
        trustee: User,
        collaboration_history: list[Collaboration],
    ):
        self.trustor = trustor
        self.trustee = trustee
        self.collaboration_history = collaboration_history

    def getTrustor(self) -> User:
        return self.trustor

    def getTrustee(self) -> User:
        return self.trustee

    def getCollaborationHistory(self) -> list[Collaboration]:
        return self.collaboration_history

