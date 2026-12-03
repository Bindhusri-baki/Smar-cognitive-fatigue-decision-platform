export const setupSocketIO = (io) => {
  io.on('connection', (socket) => {
    console.log('✅ Client connected:', socket.id);
    
    // Join user room for personalized updates
    socket.on('join-user', (userId) => {
      socket.join(`user-${userId}`);
      console.log(`User ${userId} joined their room`);
    });
    
    // Handle disconnection
    socket.on('disconnect', () => {
      console.log('❌ Client disconnected:', socket.id);
    });
  });
  
  // Helper function to emit prediction updates
  global.emitPredictionUpdate = (userId, prediction) => {
    io.to(`user-${userId}`).emit('prediction-update', prediction);
  };
  
  // Helper function to emit feature updates
  global.emitFeatureUpdate = (userId, features) => {
    io.to(`user-${userId}`).emit('feature-update', features);
  };
  
  return io;
};

