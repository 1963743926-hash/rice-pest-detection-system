// pages/training/training.js
const app = getApp();

Page({
  data: {
    modelOptions: [
      {name: 'YOLOv8n-cls (轻量)', value: 'yolov8n-cls'},
      {name: 'YOLOv8s-cls (标准)', value: 'yolov8s-cls'}
    ],
    selectedModel: {name: 'YOLOv8n-cls (轻量)', value: 'yolov8n-cls'},
    epochs: 50,
    imageSize: 224,
    imageSizes: [128, 160, 192, 224, 256],
    batchSize: 32,
    training: false,
    currentTraining: null,
    timer: null
  },

  onModelChange(e) {
    this.setData({ selectedModel: this.data.modelOptions[e.detail.value] });
  },

  onEpochsChange(e) {
    this.setData({ epochs: e.detail.value });
  },

  onImageSizeChange(e) {
    this.setData({ imageSize: this.data.imageSizes[e.detail.value] });
  },

  onBatchSizeChange(e) {
    this.setData({ batchSize: e.detail.value });
  },

  async startTraining() {
    const that = this;

    wx.showModal({
      title: '确认训练',
      content: `将使用${this.data.selectedModel.name}训练${this.data.epochs}轮，是否继续？`,
      success: async (res) => {
        if (res.confirm) {
          try {
            const r = await new Promise((resolve, reject) => {
              wx.request({
                url: `${app.globalData.apiBaseUrl}/training/start`,
                method: 'POST',
                data: {
                  model: this.data.selectedModel.value,
                  epochs: this.data.epochs,
                  image_size: this.data.imageSize,
                  batch_size: this.data.batchSize
                },
                success: (res) => resolve(res),
                fail: (err) => reject(err)
              });
            });

            if (r.data && r.data.success) {
              that.setData({ training: true, currentTraining: { status: 'running' } });
              that.startPolling(r.data.training_id);
              wx.showToast({ title: '训练已启动', icon: 'success' });
            } else {
              wx.showToast({
                title: (r.data && r.data.message) || '启动失败',
                icon: 'none'
              });wx.showToast({
  title: (r.data && r.data.message) || '启动失败',
  icon: 'none'
});
            }
          } catch (e) {
            wx.showToast({ title: '请求失败', icon: 'none' });
          }
        }
      }
    });
  },

  startPolling(trainingId) {
    const that = this;
    this.data.timer = setInterval(async () => {
      try {
        const r = await new Promise((resolve, reject) => {
          wx.request({
            url: `${app.globalData.apiBaseUrl}/training/status/${trainingId}`,
            method: 'GET',
            success: (res) => resolve(res),
            fail: (err) => reject(err)
          });
        });
        if (r.data && r.data.success) {
          const data = r.data.data;
          if (data.final_accuracy) {
            data.accuracy_percent = (data.final_accuracy * 100).toFixed(1) + '%';
          }
          that.setData({ currentTraining: data });
          if (r.data.data.status !== 'running') {
            clearInterval(that.data.timer);
            that.setData({ training: false });
            wx.showToast({ title: '训练完成', icon: 'success' });
          }
        }
      } catch (e) {
        clearInterval(that.data.timer);
      }
    }, 5000);
  },

  onUnload() {
    if (this.data.timer) clearInterval(this.data.timer);
  }
});
