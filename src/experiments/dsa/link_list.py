class Node:
    def __init__(self, value):
        self.value = value
        self.next : Node | None =  None
 
    def __repr__(self):
        return f"Node({self.value})"

#append method means add a node to the end of the linked list
#which means last node' next will point to new node and new node will become the tail of the linked list
class LinkedList:
    def __init__(self, value):
        node = Node(value)
        self.head: Node | None = node
        self.tail: Node | None = node
        self.length = 1

    def append(self, value):
        new_node = Node(value)
        # if there are no items in the linked list, then the new node will be the head and tail of the linked list
        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.length += 1
        return True
    def pop(self):
        if self.head is None:
            return None
        temp = self.head
        pre = self.head
        #reach to the node where next is None.
        while(temp.next):
            pre = temp
            temp = temp.next
        
        self.tail = pre
        self.tail.next = None
        self.length -= 1    
        if self.length == 0:
            self.head = None
            self.tail = None
        return temp

    def prepend(self, value):
        new_node = Node(value)
        if self.length == 0:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head = new_node
        self.length += 1
        return True

    def pop_first(self):
        if self.length == 0:
            return None
        if self.length == 1:
            self.head = None
            self.tail = None
        else:
            #move the head to the next node
            if self.head is not None:
                self.head = self.head.next
        self.length -= 1
        return True


    def get(self, index):
        if index < 0 or index >= self.length:
            return None
        temp = self.head
        for _ in range(index):
            if temp is not None:
                temp = temp.next
        return temp

    def set_value(self, index, value):
        temp = self.get(index)
        if temp is not None:
            temp.value = value
            return True
        return False


    def insert(self, index, value):
        if index < 0 or index > self.length:
            return False
        if index == 0:
            return self.prepend(value)
        if index == self.length:
            return self.append(value)
        new_node = Node(value)
        temp = self.get(index - 1)
        if temp is not None:
            new_node.next = temp.next
            temp.next = new_node
            self.length += 1
            return True
        return False

    def remove(self, index):
        if index < 0 or index >= self.length:
            return None
        if index == 0:
            return self.pop_first()
        if index == self.length - 1:
            return self.pop()
        prev = self.get(index - 1)
        temp = prev.next if prev is not None else None
        if prev is not None and temp is not None:
            prev.next = temp.next
            temp.next = None
            self.length -= 1
            return temp


    def reverse(self):
        temp = self.head
        self.head = self.tail
        self.tail = temp
        after = temp.next if temp is not None else None
        before = None
        for _ in range(self.length):
            if after is not None and temp is not None:
                after = temp.next
            if temp is not None:
                temp.next = before
            before = temp
            temp = after





    def print_list(self):
        # Prints every value, from head to the end of the list.

        # Start at the first node.
        temp = self.head

        # Keep going until temp moves past the last node to None.
        while temp is not None:
            print(temp.value)

            # Move to the next node.
            temp = temp.next



def main():
    linked_list = LinkedList(10)
    linked_list.append(20)
    linked_list.append(30)
    linked_list.prepend(5)
    linked_list.print_list()
    print("pop first")
    linked_list.pop_first()
    linked_list.print_list()
    print("pop first")
    linked_list.pop_first()
    linked_list.print_list()
    # print("Length of linked list:", linked_list.length)
    # linked_list.pop()
    # linked_list.print_list()
    # print("Length of linked list:", linked_list.length)
    # linked_list.pop()
    # linked_list.print_list()
    # print("Length of linked list:", linked_list.length)
    # linked_list.pop()
    # linked_list.print_list()
    # print("Length of linked list:", linked_list.length)

if __name__ == "__main__":
    main()