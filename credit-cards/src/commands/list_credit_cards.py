from .base_command import BaseCommand
from ..session import get_session
from ..models import CreditCard, CreditCardJsonSchema


class ListCreditCards(BaseCommand):
    def __init__(self, userId):
        self.userId = userId

    def execute(self):
        session = get_session()
        query = session.query(CreditCard)
        query = query.filter(CreditCard.userId == self.userId)
        credit_cards = query.all()
        schema = CreditCardJsonSchema(many=True)
        session.close()
        return schema.dump(credit_cards)
