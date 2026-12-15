#[derive(Debug, PartialEq, Eq)]
pub enum BufferError {
    Full,
    Empty,
}

pub struct CircularBuffer<T> {
    data: Vec<Option<T>>,
    start: usize, // index of the oldest element
    size: usize,
}

impl<T> CircularBuffer<T> {
    pub fn new(capacity: usize) -> Self {
        assert!(capacity >= 1, "capacity must be at least 1");
        let mut data = Vec::with_capacity(capacity);
        data.resize_with(capacity, || None);
        CircularBuffer { data, start: 0, size: 0 }
    }

    fn capacity(&self) -> usize {
        self.data.len()
    }

    pub fn is_full(&self) -> bool {
        self.size == self.capacity()
    }

    pub fn is_empty(&self) -> bool {
        self.size == 0
    }

    pub fn write(&mut self, value: T) -> Result<(), BufferError> {
        if self.is_full() {
            return Err(BufferError::Full);
        }
        let idx = (self.start + self.size) % self.capacity();
        self.data[idx] = Some(value);
        self.size += 1;
        Ok(())
    }

    pub fn overwrite(&mut self, value: T) {
        if self.is_full() {
            self.data[self.start] = Some(value);
            self.start = (self.start + 1) % self.capacity();
        } else {
            // Cannot fail: buffer is not full.
            let _ = self.write(value);
        }
    }

    pub fn read(&mut self) -> Result<T, BufferError> {
        if self.is_empty() {
            return Err(BufferError::Empty);
        }
        let value = self.data[self.start].take().expect("slot should be filled");
        self.start = (self.start + 1) % self.capacity();
        self.size -= 1;
        Ok(value)
    }

    pub fn clear(&mut self) {
        for slot in self.data.iter_mut() {
            *slot = None;
        }
        self.start = 0;
        self.size = 0;
    }
}

pub fn run(capacity: usize, ops: &[(String, i64)]) -> Vec<String> {
    let mut buf = CircularBuffer::new(capacity);
    ops.iter()
        .map(|(name, arg)| {
            let res: Result<String, BufferError> = match name.as_str() {
                "write" => buf.write(*arg).map(|_| "ok".to_string()),
                "overwrite" => {
                    buf.overwrite(*arg);
                    Ok("ok".to_string())
                }
                "read" => buf.read().map(|v| v.to_string()),
                "clear" => {
                    buf.clear();
                    Ok("ok".to_string())
                }
                _ => Err(BufferError::Empty),
            };
            res.unwrap_or_else(|_| "error".to_string())
        })
        .collect()
}
