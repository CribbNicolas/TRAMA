//! Doubly linked list of station numbers (train route).
//!
//! Nodes live in an arena (`Vec`) and link to each other by index, which keeps
//! the implementation in safe Rust while giving O(1) operations at both ends
//! and O(1) unlinking of any node.

struct Node<T> {
    value: T,
    prev: Option<usize>,
    next: Option<usize>,
}

pub struct LinkedList<T> {
    nodes: Vec<Option<Node<T>>>,
    free: Vec<usize>,
    head: Option<usize>,
    tail: Option<usize>,
    len: usize,
}

impl<T: PartialEq> LinkedList<T> {
    pub fn new() -> Self {
        LinkedList { nodes: Vec::new(), free: Vec::new(), head: None, tail: None, len: 0 }
    }

    pub fn len(&self) -> usize {
        self.len
    }

    pub fn is_empty(&self) -> bool {
        self.len == 0
    }

    fn alloc(&mut self, node: Node<T>) -> usize {
        match self.free.pop() {
            Some(i) => {
                self.nodes[i] = Some(node);
                i
            }
            None => {
                self.nodes.push(Some(node));
                self.nodes.len() - 1
            }
        }
    }

    fn node(&self, i: usize) -> &Node<T> {
        self.nodes[i].as_ref().expect("dangling index")
    }

    fn node_mut(&mut self, i: usize) -> &mut Node<T> {
        self.nodes[i].as_mut().expect("dangling index")
    }

    pub fn push(&mut self, value: T) {
        let old_tail = self.tail;
        let i = self.alloc(Node { value, prev: old_tail, next: None });
        match old_tail {
            Some(t) => self.node_mut(t).next = Some(i),
            None => self.head = Some(i),
        }
        self.tail = Some(i);
        self.len += 1;
    }

    pub fn unshift(&mut self, value: T) {
        let old_head = self.head;
        let i = self.alloc(Node { value, prev: None, next: old_head });
        match old_head {
            Some(h) => self.node_mut(h).prev = Some(i),
            None => self.tail = Some(i),
        }
        self.head = Some(i);
        self.len += 1;
    }

    pub fn pop(&mut self) -> Option<T> {
        self.tail.map(|i| self.unlink(i))
    }

    pub fn shift(&mut self) -> Option<T> {
        self.head.map(|i| self.unlink(i))
    }

    /// Removes the first element equal to `value`. Returns whether one was found.
    pub fn delete(&mut self, value: &T) -> bool {
        let mut cur = self.head;
        while let Some(i) = cur {
            let node = self.node(i);
            if node.value == *value {
                self.unlink(i);
                return true;
            }
            cur = node.next;
        }
        false
    }

    fn unlink(&mut self, i: usize) -> T {
        let node = self.nodes[i].take().expect("dangling index");
        match node.prev {
            Some(p) => self.node_mut(p).next = node.next,
            None => self.head = node.next,
        }
        match node.next {
            Some(n) => self.node_mut(n).prev = node.prev,
            None => self.tail = node.prev,
        }
        self.free.push(i);
        self.len -= 1;
        node.value
    }
}

impl<T: PartialEq> Default for LinkedList<T> {
    fn default() -> Self {
        Self::new()
    }
}

pub fn run(ops: &[(String, i64)]) -> Vec<String> {
    let mut list: LinkedList<i64> = LinkedList::new();
    let err = || "error".to_string();
    ops.iter()
        .map(|(name, arg)| match name.as_str() {
            "push" => {
                list.push(*arg);
                "ok".to_string()
            }
            "pop" => list.pop().map_or_else(err, |v| v.to_string()),
            "unshift" => {
                list.unshift(*arg);
                "ok".to_string()
            }
            "shift" => list.shift().map_or_else(err, |v| v.to_string()),
            "delete" => {
                list.delete(arg);
                "ok".to_string()
            }
            "count" => list.len().to_string(),
            _ => err(),
        })
        .collect()
}
