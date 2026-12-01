from incoming_data.collaboration import Collaboration
from incoming_data.user import User

class RecommendationRequest:
    def __init__(
            self,
            requester: User,
            candidates: list[User],
            collaboration_history: list[Collaboration],
            attributes: list[str],
            prioritized_attributes: list[str] | None):
        self.requester = requester
        self.candidates = candidates
        self.collaboration_history = collaboration_history
        self.attributes = attributes
        self.prioritized_attributes = prioritized_attributes

    def getRequester(self):
        return self.requester

    def getCandidates(self):
        return self.candidates

    def getCollaborations(self):
        return self.collaboration_history

    def getAttributes(self):
        return self.attributes

    def getPrioritizedAttributes(self):
        return self.prioritized_attributes

