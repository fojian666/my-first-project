from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from itertools import count
from typing import Dict, List, Optional


class OrderStatus(str, Enum):
    PENDING = "待接单"
    ACCEPTED = "已接单"
    DELIVERING = "配送中"
    COMPLETED = "已完成"
    CANCELED = "已取消"


@dataclass
class MenuItem:
    item_id: int
    name: str
    price: float


@dataclass
class OrderItem:
    item: MenuItem
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.item.price * self.quantity


@dataclass
class Order:
    order_id: int
    customer_name: str
    customer_phone: str
    customer_address: str
    items: List[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)

    @property
    def total_amount(self) -> float:
        return sum(i.subtotal for i in self.items)


class MenuService:
    def __init__(self) -> None:
        self._items: Dict[int, MenuItem] = {}
        self._id_gen = count(1)

    def add_item(self, name: str, price: float) -> MenuItem:
        if price <= 0:
            raise ValueError("菜品价格必须大于 0")
        item = MenuItem(next(self._id_gen), name=name, price=price)
        self._items[item.item_id] = item
        return item

    def list_items(self) -> List[MenuItem]:
        return list(self._items.values())

    def get_item(self, item_id: int) -> Optional[MenuItem]:
        return self._items.get(item_id)


class OrderService:
    def __init__(self, menu_service: MenuService) -> None:
        self._orders: Dict[int, Order] = {}
        self._id_gen = count(1001)
        self._menu_service = menu_service

    def create_order(
        self,
        customer_name: str,
        customer_phone: str,
        customer_address: str,
        ordered_items: List[tuple[int, int]],
    ) -> Order:
        if not ordered_items:
            raise ValueError("订单不能没有菜品")

        items: List[OrderItem] = []
        for item_id, quantity in ordered_items:
            menu_item = self._menu_service.get_item(item_id)
            if menu_item is None:
                raise ValueError(f"菜品不存在: {item_id}")
            if quantity <= 0:
                raise ValueError("数量必须大于 0")
            items.append(OrderItem(item=menu_item, quantity=quantity))

        order = Order(
            order_id=next(self._id_gen),
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_address=customer_address,
            items=items,
        )
        self._orders[order.order_id] = order
        return order

    def list_orders(self) -> List[Order]:
        return sorted(self._orders.values(), key=lambda x: x.created_at)

    def update_status(self, order_id: int, status: OrderStatus) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise ValueError(f"订单不存在: {order_id}")
        order.status = status
        return order

    def get_order(self, order_id: int) -> Optional[Order]:
        return self._orders.get(order_id)


class DeliverySystem:
    def __init__(self) -> None:
        self.menu = MenuService()
        self.orders = OrderService(self.menu)

    def seed_data(self) -> None:
        self.menu.add_item("红烧牛肉饭", 28.0)
        self.menu.add_item("宫保鸡丁饭", 24.0)
        self.menu.add_item("可乐", 4.0)


def _print_menu(system: DeliverySystem) -> None:
    print("\n=== 菜单 ===")
    for item in system.menu.list_items():
        print(f"{item.item_id}. {item.name} - ¥{item.price:.2f}")


def _print_orders(system: DeliverySystem) -> None:
    print("\n=== 订单列表 ===")
    orders = system.orders.list_orders()
    if not orders:
        print("暂无订单")
        return

    for order in orders:
        print(
            f"订单号: {order.order_id} | 客户: {order.customer_name} | "
            f"状态: {order.status.value} | 总价: ¥{order.total_amount:.2f}"
        )


def run_demo() -> None:
    system = DeliverySystem()
    system.seed_data()

    print("欢迎使用外卖管理系统（演示版）")
    while True:
        print("\n1. 查看菜单\n2. 创建订单\n3. 查看订单\n4. 更新订单状态\n0. 退出")
        choice = input("请选择操作: ").strip()

        try:
            if choice == "1":
                _print_menu(system)
            elif choice == "2":
                name = input("客户姓名: ").strip()
                phone = input("联系电话: ").strip()
                address = input("配送地址: ").strip()
                _print_menu(system)
                raw_items = input("输入菜品和数量（格式: 1:2,3:1）: ").strip()
                ordered_items = []
                for pair in raw_items.split(","):
                    item_id_str, qty_str = pair.split(":")
                    ordered_items.append((int(item_id_str), int(qty_str)))

                order = system.orders.create_order(name, phone, address, ordered_items)
                print(
                    f"创建成功，订单号: {order.order_id}，总金额: ¥{order.total_amount:.2f}"
                )
            elif choice == "3":
                _print_orders(system)
            elif choice == "4":
                order_id = int(input("订单号: ").strip())
                print("可选状态: 1待接单 2已接单 3配送中 4已完成 5已取消")
                status_no = input("输入状态编号: ").strip()
                status_map = {
                    "1": OrderStatus.PENDING,
                    "2": OrderStatus.ACCEPTED,
                    "3": OrderStatus.DELIVERING,
                    "4": OrderStatus.COMPLETED,
                    "5": OrderStatus.CANCELED,
                }
                status = status_map[status_no]
                updated = system.orders.update_status(order_id, status)
                print(f"更新成功，订单 {updated.order_id} 当前状态: {updated.status.value}")
            elif choice == "0":
                print("已退出系统")
                break
            else:
                print("无效选择")
        except Exception as exc:
            print(f"操作失败: {exc}")


if __name__ == "__main__":
    run_demo()
