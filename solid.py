from abc import ABC, abstractmethod
from typing import List, Dict
from dataclasses import dataclass
from decimal import Decimal


# S - Single Responsability Principle: Each class has ONE reason to change to change

@dataclass
class Product:
    """Handle product data only"""
    name: str
    price: Decimal
    category: str


class PriceCalculator:
    """Handle Price calculation only"""
    @staticmethod
    def calculate_discount(price: Decimal, discount_rate: float) -> Decimal:
        return price * Decimal(1 - discount_rate)
    

class OrderValidator:
    """Handle order validation only"""
    @staticmethod
    def validate_order(items: List[Product]) -> bool:
        return len(items) > 0 and all(item.price for item in items)
    

# O - Open/Closed: Open for extension, closed for modification
class NotificationSender(ABC):
    """Base class - closed for modification"""
    @abstractmethod
    def send(self, message: str, recipient: str) -> bool:
        pass


class EmailSender(NotificationSender):
    """Extension - open for new implementation"""
    def send(self, message: str, recipient: str) -> bool:
        print(f"Email sent to {recipient}: {message}")
        return True
    

class SMSSender(NotificationSender):
    """Another extension without modifying existing code"""
    def send(self, message: str, recipient: str) -> bool:
        print(f"SMS sent to {recipient}: {message}")
        return True
    

# L - Liskov Substitution: Subtypes must be substitutable for base types
class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount: Decimal) -> Dict[str, str]:
        pass


class CreditCardProcessor(PaymentProcessor):
    def process_payment(self, amount: Decimal) -> Dict[str, str]:
        # Returns same structure as base class expects
        return {
            "status": "success",
            "transaction_id": f"CC_{amount}",
            "method": "credit_card"
        }
    

class PayPalProcessor(PaymentProcessor):
    def process_payment(self, amount: Decimal) -> Dict[str, str]:
        # Same interface, different implementation
        return {
            "status": "success",
            "transaction_id": f"PP_{amount}",
            "method": "paypal"
        }
    

# I-  Interface segregation: Many specific interfaces > one general interface
class Readable(ABC):
    @abstractmethod
    def read(self) -> str:
        pass


class Writable(ABC):
    @abstractmethod
    def write(self, data: str) -> str:
        pass


class OrderLogger(Readable, Writable):
    """Implement only needed interfaces"""
    def __init__(self):
        self._log = ""


    def read(self) -> str:
        return self._log
    

    def write(self, data: str) -> str:
        self._log += f"{data}\n"


class OrderReader(Readable):
    """Only needs reading capability"""
    def read(self) -> str:
        return "Order data from database"


# D - Dependency Inversion: Depend on abstractions, not concretions
class OrderService:
    """High level module depends on abstractions"""
    def __init__(self, payment_processor: PaymentProcessor, notification_sender: NotificationSender, logger: Writable):
        self._payment_processor = payment_processor
        self._notification_sender = notification_sender
        self._logger = logger


    def process_order(self, items: List[Product], customer_email: str) -> bool:
        # Validate order
        if not OrderValidator.validate_order(items):
            self._logger.write("❌ Order validation failed")
            return False
        
        # Calculate totat
        total = sum(item.price for item in items)

        # Process payment (depends on abstraction)
        payment_result = self._payment_processor.process_payment(total)

        if payment_result["status"] == "success":
            # Send notification (depends on abstraction)
            self._notification_sender.send(
                f"Order confirmed! Total: ${total}", 
                customer_email
            )
            self._logger.write(f"✅ Order processed: {payment_result["transaction_id"]}")
            return True
        
        self._logger.write("❌ Payment failed")
        return False
    

# Usage Example - Easy to test and extends
if __name__ == "__main__":
    # Create products
    products = [
        Product("Laptop", Decimal("99.99"), "Electronics"),
        Product("Mouse", Decimal("29.99"), "Electronics")
    ]

    # Inject dependencies (loose coupling!)
    order_service = OrderService(
        payment_processor=CreditCardProcessor(),
        notification_sender=EmailSender(),
        logger=OrderLogger()
    )

    # Process order
    success = order_service.process_order(products, "customer@email.com")
    print(f"Order processed: {success}")