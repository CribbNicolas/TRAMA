//! Doubly linked list (train route), implemented over an index arena.

#[derive(Clone, Copy)]
struct Node {
    value: i64,
    prev: Option<usize>,
    next: Option<usize>,
}

pub struct LinkedList {
    nodes: Vec<Option<Node>>,
    free: Vec<usize>,
    head: Option<usize>,
    tail: Option<usize>,
    len: usize,
}

impl LinkedList {
    pub fn new() -> Self {
        LinkedList { nodes: Vec::new(), free: Vec::new(), head: None, tail: None, len: 0 }
    }

    pub fn len(&self) -> usize {
        self.len
    }

    pub fn is_empty(&self) -> bool {
        self.len == 0
    }

    fn node(&self, idx: usize) -> &Node {
        self.nodes[idx].as_ref().expect("dangling index")
    }

    fn node_mut(&mut self, idx: usize) -> &mut Node {
        self.nodes[idx].as_mut().expect("dangling index")
    }

    fn alloc(&mut self, node: Node) -> usize {
        if let Some(idx) = self.free.pop() {
            self.nodes[idx] = Some(node);
            idx
        } else {
            self.nodes.push(Some(node));
            self.nodes.len() - 1
        }
    }

    pub fn push(&mut self, value: i64) {
        let idx = self.alloc(Node { value, prev: self.tail, next: None });
        match self.tail {
            Some(t) => self.node_mut(t).next = Some(idx),
            None => self.head = Some(idx),
        }
        self.tail = Some(idx);
        self.len += 1;
    }

    pub fn unshift(&mut self, value: i64) {
        let idx = self.alloc(Node { value, prev: None, next: self.head });
        match self.head {
            Some(h) => self.node_mut(h).prev = Some(idx),
            None => self.tail = Some(idx),
        }
        self.head = Some(idx);
        self.len += 1;
    }

    fn unlink(&mut self, idx: usize) -> i64 {
        let node = self.nodes[idx].take().expect("dangling index");
        match node.prev {
            Some(p) => self.node_mut(p).next = node.next,
            None => self.head = node.next,
        }
        match node.next {
            Some(n) => self.node_mut(n).prev = node.prev,
            None => self.tail = node.prev,
        }
        self.free.push(idx);
        self.len -= 1;
        node.value
    }

    pub fn pop(&mut self) -> Option<i64> {
        self.tail.map(|t| self.unlink(t))
    }

    pub fn shift(&mut self) -> Option<i64> {
        self.head.map(|h| self.unlink(h))
    }

    /// Removes the first element equal to `value`; returns whether one was found.
    pub fn delete(&mut self, value: i64) -> bool {
        let mut cur = self.head;
        while let Some(idx) = cur {
            let node = *self.node(idx);
            if node.value == value {
                self.unlink(idx);
                return true;
            }
            cur = node.next;
        }
        false
    }
}

impl Default for LinkedList {
    fn default() -> Self {
        Self::new()
    }
}

pub fn run(operations: &[(String, i64)]) -> Vec<String> {
    let mut list = LinkedList::new();
    let err = || "error".to_string();
    let mut out = Vec::with_capacity(operations.len());
    for (name, arg) in operations {
        let res = match name.as_str() {
            "push" => {
                list.push(*arg);
                "ok".to_string()
            }
            "unshift" => {
                list.unshift(*arg);
                "ok".to_string()
            }
            "pop" => list.pop().map_or_else(err, |v| v.to_string()),
            "shift" => list.shift().map_or_else(err, |v| v.to_string()),
            "delete" => {
                list.delete(*arg);
                "ok".to_string()
            }
            "count" => list.len().to_string(),
            _ => err(),
        };
        out.push(res);
    }
    out
}
