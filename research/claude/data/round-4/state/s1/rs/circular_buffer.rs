//! Fixed-capacity circular buffer.

#[derive(Debug, PartialEq, Eq)]
pub enum BufferError {
    Full,
    Empty,
}

pub struct CircularBuffer {
    data: Vec<Option<i64>>,
    start: usize, // index of the oldest element
    len: usize,
}

impl CircularBuffer {
    pub fn new(capacity: usize) -> Self {
        CircularBuffer { data: vec![None; capacity], start: 0, len: 0 }
    }

    fn capacity(&self) -> usize {
        self.data.len()
    }

    pub fn is_full(&self) -> bool {
        self.len == self.capacity()
    }

    pub fn write(&mut self, value: i64) -> Result<(), BufferError> {
        if self.is_full() {
            return Err(BufferError::Full);
        }
        let idx = (self.start + self.len) % self.capacity();
        self.data[idx] = Some(value);
        self.len += 1;
        Ok(())
    }

    pub fn overwrite(&mut self, value: i64) -> Result<(), BufferError> {
        if self.capacity() == 0 {
            return Err(BufferError::Full);
        }
        if self.is_full() {
            self.data[self.start] = Some(value);
            self.start = (self.start + 1) % self.capacity();
            Ok(())
        } else {
            self.write(value)
        }
    }

    pub fn read(&mut self) -> Result<i64, BufferError> {
        if self.len == 0 {
            return Err(BufferError::Empty);
        }
        let value = self.data[self.start].take().expect("occupied slot");
        self.start = (self.start + 1) % self.capacity();
        self.len -= 1;
        Ok(value)
    }

    pub fn clear(&mut self) {
        for slot in self.data.iter_mut() {
            *slot = None;
        }
        self.start = 0;
        self.len = 0;
    }
}

pub fn run(capacity: usize, operations: &[(String, i64)]) -> Vec<String> {
    let mut buf = CircularBuffer::new(capacity);
    let mut out = Vec::with_capacity(operations.len());
    for (name, arg) in operations {
        let res = match name.as_str() {
            "write" => buf.write(*arg).map(|_| "ok".to_string()),
            "overwrite" => buf.overwrite(*arg).map(|_| "ok".to_string()),
            "read" => buf.read().map(|v| v.to_string()),
            "clear" => {
                buf.clear();
                Ok("ok".to_string())
            }
            _ => Err(BufferError::Empty),
        };
        out.push(res.unwrap_or_else(|_| "error".to_string()));
    }
    out
}
